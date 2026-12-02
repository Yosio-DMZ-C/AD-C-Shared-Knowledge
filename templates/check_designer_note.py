#!/usr/bin/env python3
"""AD&C authoring-only Designer's Note update verifier (standard-library only).

Usage: python3 templates/check_designer_note.py check input.json
       python3 templates/check_designer_note.py --self-test

Input JSON: change_kind=substantive|simple_bugfix; substantive requires
note_after, note_before and designer_note_update, or new_note=true for a
newly created note with no earlier source. Bugfix exemption requires an explicit
reason and a human assertion that existing behavior/semantics remain unchanged.
Never writes Playbook, Note, or KB. Verifies local text difference only.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

PLACEHOLDERS = {"", "なし", "特になし", "未定", "未記入", "更新なし", "n/a", "na", "none", "-", "同上"}


def meaningful(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    content = value.strip().replace("\r\n", "\n")
    if content.casefold() in PLACEHOLDERS or len(content) < 8:
        return ""
    return content


def failure(reason: str, **details: Any) -> dict[str, Any]:
    return {"status": "FAIL", "reason": reason, "details": details, "note_verified": False}


def read_note(path: Any) -> tuple[Path, str, str]:
    if not isinstance(path, str) or not path.strip():
        raise ValueError("note path is missing")
    p = Path(path).resolve()
    if not p.is_file():
        raise ValueError(f"note not available: {p}")
    raw = p.read_bytes()
    return p, raw.decode("utf-8-sig").replace("\r\n", "\n"), hashlib.sha256(raw).hexdigest()


def check(data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict):
        return failure("INPUT_NOT_OBJECT")
    kind = data.get("change_kind", "substantive")
    if kind not in ("substantive", "simple_bugfix"):
        return failure("UNKNOWN_CHANGE_KIND", value=kind)
    if kind == "simple_bugfix":
        reason = meaningful(data.get("bugfix_reason"))
        if not reason or data.get("behavior_unchanged") is not True:
            return failure("BUGFIX_EXCEPTION_NEEDS_REASON_AND_BEHAVIOR_UNCHANGED_ASSERTION")
        # It is impossible to prove bugfix-only semantics from a declaration alone.
        return {"status": "EXEMPT_DECLARED", "note_verified": False,
                "bugfix_reason": reason,
                "limitation": "単純な不具合修正という申告の妥当性は自動検証していない。意味・条件・振る舞いの変更ならNote記録が必要"}
    update = meaningful(data.get("designer_note_update"))
    if not update:
        return failure("MISSING_DESIGNER_NOTE_UPDATE_TEXT")
    after = data.get("note_after")
    if not after:
        return failure("MISSING_NOTE_AFTER_PATH")
    try:
        after_path, after_text, after_hash = read_note(after)
    except (ValueError, UnicodeError, OSError) as exc:
        return failure("AFTER_NOTE_UNREADABLE", message=str(exc))
    if update not in after_text:
        return failure("UPDATE_TEXT_NOT_FOUND_IN_SAVED_NOTE", note=str(after_path))
    new_note = data.get("new_note", False)
    if not isinstance(new_note, bool):
        return failure("INVALID_NEW_NOTE_FLAG")
    if new_note:
        if data.get("note_before"):
            return failure("NEW_NOTE_CANNOT_HAVE_BASELINE_PATH")
        return {"status": "PASS_NEW_NOTE_DECLARED", "note_verified": True,
                "note_after": str(after_path), "after_sha256": after_hash,
                "limitation": "新規Noteであることは申告。既存Noteが本当に無かったかは独立に未検証"}
    before = data.get("note_before")
    if not before:
        return failure("MISSING_NOTE_BEFORE_BASELINE", note=str(after_path))
    try:
        before_path, before_text, before_hash = read_note(before)
    except (ValueError, UnicodeError, OSError) as exc:
        return failure("BEFORE_NOTE_UNREADABLE", message=str(exc))
    if before_path == after_path:
        return failure("SAME_NOTE_PATH_FOR_BEFORE_AND_AFTER")
    if before_hash == after_hash or before_text == after_text:
        return failure("NOTE_NOT_UPDATED", before_sha256=before_hash, after_sha256=after_hash)
    if update in before_text:
        return failure("UPDATE_TEXT_ALREADY_IN_OLD_NOTE", note=str(before_path))
    # An appended reason does not excuse deleting an earlier design decision.
    # Compare normalized nonblank lines: reordering may be allowed, losing content
    # needs an explicit account of what was intentionally withdrawn.
    old_lines=Counter(line.strip() for line in before_text.splitlines() if line.strip())
    new_lines=Counter(line.strip() for line in after_text.splitlines() if line.strip())
    missing=list((old_lines-new_lines).elements())
    if missing:
        rationale=meaningful(data.get("intentional_change_reason"))
        evidence=meaningful(data.get("decision_evidence_ref"))
        if not rationale or not evidence:
            return failure("PRIOR_NOTE_REASON_REMOVED_OR_REWRITTEN",
                           missing_count=len(missing),examples=missing[:3],
                           required=["intentional_change_reason","decision_evidence_ref"])
        return {"status":"REVIEW_REQUIRED", "note_verified":False,
                "before_sha256":before_hash,"after_sha256":after_hash,
                "missing_count":len(missing), "examples":missing[:3],
                "intentional_change_reason":rationale,
                "decision_evidence_ref":evidence,
                "limitation":"旧理由の削除・書換えが申告された。既存の採否権限による判断が必要で、検査器だけでPASSにしない"}
    return {"status": "PASS", "note_verified": True,
            "note_before": str(before_path), "note_after": str(after_path),
            "before_sha256": before_hash, "after_sha256": after_hash,
            "checked_excerpt": update,
            "limitation": "保存済み本文への新規追記を文字列で確認。設計内容の正しさ、採用・本番適用、改訂の意味は自動判定しない"}


def self_test() -> dict[str, Any]:
    tested=[]
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        before=root/"old.md";after=root/"new.md"
        before.write_text("# Designer Note\n既存の決定は保持。\n",encoding="utf-8")
        new="共通の意味変更理由をNoteへ記録し、専門Playbook側の旧状態は維持。"
        after.write_text(before.read_text(encoding="utf-8")+new+"\n",encoding="utf-8")
        base={"change_kind":"substantive","note_before":str(before),"note_after":str(after),"designer_note_update":new}
        def test(label,data,expected):
            result=check(data)
            assert result["status"]==expected, (label,result)
            tested.append(label)
        test("real_note_update",base,"PASS")
        test("missing_update_field",{**base,"designer_note_update":""},"FAIL")
        test("placeholder_rejected",{**base,"designer_note_update":"更新なし"},"FAIL")
        test("unchanged_note",{**base,"note_after":str(before),"note_before":str(after)},"FAIL")
        test("same_paths",{**base,"note_before":str(after)},"FAIL")
        test("no_before_note",{**base,"note_before":""},"FAIL")
        test("missing_after",{**base,"note_after":str(root/"missing.md")},"FAIL")
        test("update_not_present",{**base,"designer_note_update":"別の意図を追記したと書いたが本文にはない"},"FAIL")
        old=root/"samefrag.md"; old.write_text(new+"\n古い説明\n",encoding="utf-8")
        test("already_in_old_note",{**base,"note_before":str(old)},"FAIL")
        test("simple_bugfix_exemption",{"change_kind":"simple_bugfix","bugfix_reason":"誤って参照していたファイルパスのみを修正。","behavior_unchanged":True},"EXEMPT_DECLARED")
        test("bugfix_without_reason",{"change_kind":"simple_bugfix","behavior_unchanged":True},"FAIL")
        test("bugfix_changes_behavior",{"change_kind":"simple_bugfix","bugfix_reason":"意味や状態遷移の更新を実施。","behavior_unchanged":False},"FAIL")
        test("new_note",{"change_kind":"substantive","new_note":True,"note_after":str(after),"designer_note_update":new},"PASS_NEW_NOTE_DECLARED")
        test("new_note_with_baseline",{**base,"new_note":True},"FAIL")
        # Reviewer: replacing all old reasoning while adding a new line is NOT PASS.
        removed=root/"removed.md"
        removed.write_text("# Designer Note\n"+new+"\n",encoding="utf-8")
        test("deleted_reason_with_new_addition",{**base,"note_after":str(removed)},"FAIL")
        test("deleted_reason_with_rationale_only",{**base,"note_after":str(removed),
             "intentional_change_reason":"以前の理由を明示的に撤回した"},"FAIL")
        test("deleted_reason_with_evidence_requires_review",{**base,"note_after":str(removed),
             "intentional_change_reason":"以前の理由を明示的に撤回した",
             "decision_evidence_ref":"case:approved-decision-01"},"REVIEW_REQUIRED")
        test("prior_reason_preserved_with_addition",base,"PASS")
        test("unknown_kind",{"change_kind":"invalid"},"FAIL")
    return {"status":"PASS","cases":len(tested),"tests":tested}


def main(argv: list[str] | None = None) -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",nargs="?",choices=["check"])
    p.add_argument("input",nargs="?",help="UTF-8 JSON request")
    p.add_argument("--self-test",action="store_true")
    args=p.parse_args(argv)
    try:
        if args.self_test:
            result=self_test()
        elif args.mode == "check" and args.input:
            result=check(json.loads(Path(args.input).read_text(encoding="utf-8-sig")))
        else:
            p.error("provide 'check request.json' or --self-test")
    except (ValueError,OSError,UnicodeError,AssertionError,json.JSONDecodeError) as exc:
        result=failure("EXECUTION_ERROR",message=str(exc))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result["status"] in ("PASS","PASS_NEW_NOTE_DECLARED","EXEMPT_DECLARED") else 2

if __name__ == "__main__":
    raise SystemExit(main())

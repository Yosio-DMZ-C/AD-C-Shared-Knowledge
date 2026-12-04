// AD&C DFAM parts v1.0.0 — original generic geometry, units mm.
// use <parts.scad>; modules are independent of example dispatch.
$fn=64;
part="spring";
variant=0;
e=0.02;
module axis_x(){ multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]]) children(); }
module leaf_spring(L=30,t=1.6,h=5,anchor=8,base_w=12,root=4){
    assert(L>root+2*t && t>=0.8 && h>0 && anchor>2 && base_w>3*t && root>0);
    union(){
        translate([0,-base_w/2,0]) cube([anchor,base_w,h]);
        linear_extrude(h) hull(){translate([anchor-0.5,0]) circle(d=2*t);translate([anchor+root,0]) circle(d=t);}
        linear_extrude(h) hull(){translate([anchor+root,0]) circle(d=t);translate([anchor+L-t/2,0]) circle(d=t);}
    }
}
module snap_male(L=28,t=1.6,gap=4,barb=1.2,h=4,anchor=8,lead=6,base_w=14){
    a=gap/2; b=a+t; s=L-lead-2;
    assert(t>=0.8 && gap>2*barb && L>lead+10 && lead>0 && barb>0 && base_w>2*(b+barb) && h>0 && anchor>1);
    union(){
        translate([-anchor,-base_w/2,0]) cube([anchor,base_w,h]);
        for(side=[-1,1]) scale([1,side,1]) linear_extrude(h)
            polygon([[-0.5,a],[-0.5,b+1],[4,b],[s,b],[s,b+barb],[s+2,b+barb],[L,b],[L,a]]);
    }
}
module snap_receiver(L=28,t=1.6,gap=4,barb=1.2,h=4,lead=6,c=0.25,wall=3,base=1.2){
    b=gap/2+t; s=L-lead-2; inner=b+c; outer=inner+wall;
    assert(t>=0.8 && L>lead+10 && gap>2*barb && c>0 && wall>barb && base>0 && s>5 && h>0);
    difference(){
        union(){translate([0,-outer,0]) cube([L+4,2*outer,base]);
            for(side=[-1,1]) scale([1,side,1]) translate([0,0,base-0.02]) linear_extrude(h+0.02)
                polygon([[0,inner+1],[4,inner],[L+4,inner],[L+4,outer],[0,outer]]);}
        for(side=[-1,1]) scale([1,side,1]) translate([s-c,inner-0.02,base]) cube([L-s+c+0.6,wall+0.04,h+0.04]);
    }
}
// Hinge: X axis, center at Y=0,Z=0.8*R. A has two knuckles, B one.
module hinge_barrel(x,len,R=5,pin_d=4,c=0.25){
    r=pin_d/2+c;
    assert(len>0 && 0.8*R>r+0.8 && R>sqrt(2)*r+0.8 && pin_d>0 && c>0);
    translate([x,0,0.8*R]) axis_x() linear_extrude(len) difference(){
        intersection(){circle(R);polygon([[-0.6*R,-0.8*R],[0.6*R,-0.8*R],[R,-0.4*R],[R,R],[-R,R],[-R,-0.4*R]]);}
        union(){circle(r);polygon([[-r/sqrt(2),r/sqrt(2)],[0,sqrt(2)*r],[r/sqrt(2),r/sqrt(2)]]);}
    }
}
module hinge_leaf(which="a",W=32,mid=12,R=5,pin_d=4,c=0.25,ax_gap=0.4,leaf=17,h=3){
    k=(W-mid-2*ax_gap)/2;
    assert((which=="a"||which=="b") && k>2 && mid>2 && ax_gap>0 && leaf>2 && h>0 && h<R);
    scale([1,which=="a"?1:-1,1]) union(){
        translate([0,R+c,0]) cube([W,leaf,h]);
        for(seg=which=="a"?[[0,k],[W-k,k]]:[[k+ax_gap,mid]]){
            hinge_barrel(seg[0],seg[1],R,pin_d,c);
            translate([seg[0],R-1.5,0]) cube([seg[1],c+2.3,h]);
        }
    }
}
module hinge_pin(W=32,d=4,head=7,head_h=2){
    assert(W>0 && d>0 && head>d && head_h>0);
    union(){cylinder(d=head,h=head_h);translate([0,0,head_h-0.02]) cylinder(d=d,h=W+1+0.02);}
}
// Diamond: d is full diagonal; clearance c is normal to the four faces.
module diamond2(d){polygon([[0,d/2],[d/2,0],[0,-d/2],[-d/2,0]]);}
module fit_pin(L=24,d=8,flat=0.8,lead=3){
    assert(L>lead+1 && d>2 && flat>0 && flat<d/4 && lead>0);
    translate([0,0,d/2-flat]) intersection(){
        axis_x() union(){linear_extrude(L-lead+0.02) diamond2(d);
            translate([0,0,L-lead]) linear_extrude(lead,scale=0.8) diamond2(d);}
        translate([-1,-d,-d/2+flat]) cube([L+2,2*d,2*d]);
    }
}
module fit_socket(L=20,d=8,c=0.25,wall=3){
    D=d+2*sqrt(2)*c; S=D+2*wall;
    assert(L>0 && d>2 && c>0 && wall>=1.2);
    difference(){translate([0,-S/2,0]) cube([L,S,S]);
        translate([-0.02,0,S/2]) axis_x() linear_extrude(L+0.04) diamond2(D);}
}
module rib_bracket(L=40,W=26,H=30,base=3,wall=3,rib=2.4,n=2){
    assert(L>wall+4 && H>base+4 && W>n*rib+4 && n>=1 && n==floor(n) && rib>=0.8 && base>0 && wall>0);
    union(){cube([L,W,base]);cube([wall,W,H]);
        for(i=[1:n]) translate([0,i*W/(n+1)+rib/2,0]) rotate([90,0,0]) linear_extrude(rib)
            polygon([[wall-0.6,base-0.6],[L-3,base-0.6],[wall-0.6,H-3]]);}
}
module support_fin(L=24,H=24,web=0.8,pad=7,pad_h=0.6,tine=0.8,neck=1.4,pitch=5,embed=0.2){
    assert(L>pitch && H>neck+pad_h && web>=0.8 && pad>web && pad_h>0 && tine>=0.4 && pitch>tine && neck>0 && embed>0);
    union(){translate([0,-pad/2,0]) cube([L,pad,pad_h]);
        translate([0,-web/2,pad_h-0.02]) cube([L,web,H-neck-pad_h+0.02]);
        for(x=[pitch/2:pitch:L-tine]) translate([x-tine/2,-web/2,H-neck-0.02]) cube([tine,web,neck+embed+0.02]);}
}
module support_demo(){
    union(){cube([4,14,27]);translate([0,0,24]) cube([34,14,3]);translate([8,7,0]) support_fin();}
}
module texture_mask(L=42,W=30,pitch=5,width=1.2,angle=45,pattern="diamond",margin=2){
    assert(L>2*margin && W>2*margin && pitch>width && width>=0.4 && (pattern=="diamond"||pattern=="parallel"));
    intersection(){translate([margin,margin]) square([L-2*margin,W-2*margin]);
        translate([L/2,W/2]) union(){for(a=pattern=="diamond"?[angle,angle+90]:[angle]) rotate(a)
            for(i=[-ceil((L+W)/pitch):ceil((L+W)/pitch)]) translate([i*pitch-width/2,-L-W]) square([width,2*(L+W)]);}}
}
module texture_tile(L=42,W=30,base=2.4,pitch=5,width=1.2,depth=0.8,angle=45,pattern="diamond",recess=false){
    assert(base>depth+0.8 && depth>0);
    if(recess) difference(){cube([L,W,base]);translate([0,0,base-depth]) linear_extrude(depth+0.02) texture_mask(L,W,pitch,width,angle,pattern);}
    else union(){cube([L,W,base]);translate([0,0,base-0.02]) linear_extrude(depth+0.02) texture_mask(L,W,pitch,width,angle,pattern);}
}
// Example dispatch. All printable sample STL origins are at Z=0.
if(part=="spring") leaf_spring(L=variant?38:30,t=variant?2:1.6);
else if(part=="snap_male") snap_male(L=variant?34:28,t=variant?2:1.6);
else if(part=="snap_receiver") snap_receiver(L=variant?34:28,t=variant?2:1.6);
else if(part=="hinge_a") hinge_leaf("a",W=variant?38:32);
else if(part=="hinge_b") hinge_leaf("b",W=variant?38:32);
else if(part=="hinge_pin") hinge_pin(W=variant?38:32);
else if(part=="fit_pin") fit_pin(d=variant?10:8);
else if(part=="fit_socket") fit_socket(d=variant?10:8);
else if(part=="rib") rib_bracket(n=variant?3:2);
else if(part=="fin") support_fin(L=variant?34:24);
else if(part=="support_demo") support_demo();
else if(part=="texture") texture_tile(pattern=variant?"parallel":"diamond",recess=variant!=0);
else assert(false,str("Unknown part: ",part));

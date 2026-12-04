use <../parts.scad>
$fn=64;
check="snap";
angle=0;
variant=0;
W=variant?38:32;
L=variant?34:28;
t=variant?2:1.6;
d=variant?10:8;
if(check=="snap") intersection(){translate([0,0,1.21]) snap_male(L=L,t=t);snap_receiver(L=L,t=t);}
else if(check=="hinge") intersection(){hinge_leaf("a",W=W);translate([0,0,4]) rotate([angle,0,0]) translate([0,0,-4]) hinge_leaf("b",W=W);}
else if(check=="pin") intersection(){translate([0,0,(d+2*sqrt(2)*0.25+6)/2-(d/2-0.8)]) fit_pin(d=d);fit_socket(d=d);}
else if(check=="shaft") intersection(){union(){hinge_leaf("a",W=W);hinge_leaf("b",W=W);}translate([-2.2,0,4]) rotate([0,90,0]) hinge_pin(W=W);}

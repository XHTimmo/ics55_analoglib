v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {al55_ctat_core   /   Forward voltage at externally forced current} -240 -150 0 0 0.4 0.4 {layer=4}
C {iopin.sym} -240 0 0 0 {name=P0 lab=vbe}
C {iopin.sym} -240 40 0 0 {name=P1 lab=sub}
C {ics55_pr/vpnp1p2_2x_lp.sym} 0 0 0 0 {name=Qbe  format="X@name @pinlist @model"}
C {lab_pin.sym} 20 -30 0 1 {name=L0_0 lab=sub}
C {lab_pin.sym} -20 0 0 0 {name=L0_1 lab=sub}
C {lab_pin.sym} 20 30 0 1 {name=L0_2 lab=vbe}

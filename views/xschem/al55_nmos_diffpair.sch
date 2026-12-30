v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {al55_nmos_diffpair   /   External tail bias required} -240 -150 0 0 0.4 0.4 {layer=4}
C {iopin.sym} -240 0 0 0 {name=P0 lab=inp}
C {iopin.sym} -240 40 0 0 {name=P1 lab=inn}
C {iopin.sym} -240 80 0 0 {name=P2 lab=dp}
C {iopin.sym} -240 120 0 0 {name=P3 lab=dn}
C {iopin.sym} -240 160 0 0 {name=P4 lab=tail}
C {iopin.sym} -240 200 0 0 {name=P5 lab=bulk}
C {ics55_pr/nmod3p3_lp.sym} 0 0 0 0 {name=Mp w=4u l=1u nf=1 mr=1 m=1}
C {lab_pin.sym} 20 -30 0 1 {name=L0_0 lab=dp}
C {lab_pin.sym} -20 0 0 0 {name=L0_1 lab=inp}
C {lab_pin.sym} 20 30 0 1 {name=L0_2 lab=tail}
N 20 0 175 0 {}
C {lab_pin.sym} 175 0 0 1 {name=L0_3 lab=bulk}
C {ics55_pr/nmod3p3_lp.sym} 400 0 0 0 {name=Mn w=4u l=1u nf=1 mr=1 m=1}
C {lab_pin.sym} 420 -30 0 1 {name=L1_0 lab=dn}
C {lab_pin.sym} 380 0 0 0 {name=L1_1 lab=inn}
C {lab_pin.sym} 420 30 0 1 {name=L1_2 lab=tail}
N 420 0 575 0 {}
C {lab_pin.sym} 575 0 0 1 {name=L1_3 lab=bulk}

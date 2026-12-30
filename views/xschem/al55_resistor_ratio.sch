v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {al55_resistor_ratio   /   Upper to lower segment ratio N:1} -240 -150 0 0 0.4 0.4 {layer=4}
C {iopin.sym} -240 0 0 0 {name=P0 lab=hi}
C {iopin.sym} -240 40 0 0 {name=P1 lab=tap}
C {iopin.sym} -240 80 0 0 {name=P2 lab=lo}
C {iopin.sym} -240 120 0 0 {name=P3 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 0 0 0 0 {name=RRtop_0 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 0 -30 0 0 {name=L0_0 lab=hi}
C {lab_pin.sym} 0 30 0 0 {name=L0_1 lab=rtop_1}
N 20 0 175 0 {}
C {lab_pin.sym} 175 0 0 1 {name=L0_2 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 400 0 0 0 {name=RRtop_1 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 400 -30 0 0 {name=L1_0 lab=rtop_1}
C {lab_pin.sym} 400 30 0 0 {name=L1_1 lab=rtop_2}
N 420 0 575 0 {}
C {lab_pin.sym} 575 0 0 1 {name=L1_2 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 800 0 0 0 {name=RRtop_2 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 800 -30 0 0 {name=L2_0 lab=rtop_2}
C {lab_pin.sym} 800 30 0 0 {name=L2_1 lab=rtop_3}
N 820 0 975 0 {}
C {lab_pin.sym} 975 0 0 1 {name=L2_2 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 1200 0 0 0 {name=RRtop_3 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 1200 -30 0 0 {name=L3_0 lab=rtop_3}
C {lab_pin.sym} 1200 30 0 0 {name=L3_1 lab=tap}
N 1220 0 1375 0 {}
C {lab_pin.sym} 1375 0 0 1 {name=L3_2 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 0 220 0 0 {name=RRlow w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 0 190 0 0 {name=L4_0 lab=tap}
C {lab_pin.sym} 0 250 0 0 {name=L4_1 lab=lo}
N 20 220 175 220 {}
C {lab_pin.sym} 175 220 0 1 {name=L4_2 lab=sub}

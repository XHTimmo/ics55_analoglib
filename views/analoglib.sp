* ICS55 AnalogLib - include models separately
* Unit reference, parallel output units
.subckt al55_nmos_mirror ref out src bulk
Xref ref ref src bulk nmod3p3_lp w=4u l=1u nf=1 mr=1
Xout0 out ref src bulk nmod3p3_lp w=4u l=1u nf=1 mr=1
.ends al55_nmos_mirror

* External tail bias required
.subckt al55_nmos_diffpair inp inn dp dn tail bulk
Xp dp inp tail bulk nmod3p3_lp w=4u l=1u nf=1 mr=1
Xn dn inn tail bulk nmod3p3_lp w=4u l=1u nf=1 mr=1
.ends al55_nmos_diffpair

* Unit reference, parallel output units
.subckt al55_pmos_mirror ref out src bulk
Xref ref ref src bulk pmod3p3_lp w=8u l=1u nf=1 mr=1
Xout0 out ref src bulk pmod3p3_lp w=8u l=1u nf=1 mr=1
.ends al55_pmos_mirror

* External tail bias required
.subckt al55_pmos_diffpair inp inn dp dn tail bulk
Xp dp inp tail bulk pmod3p3_lp w=8u l=1u nf=1 mr=1
Xn dn inn tail bulk pmod3p3_lp w=8u l=1u nf=1 mr=1
.ends al55_pmos_diffpair

* Matched PMOS current-source loads, external gate bias
.subckt al55_active_load dp dn bias vdd
Xp dp bias vdd vdd pmod3p3_lp w=8u l=1u nf=1 mr=1
Xn dn bias vdd vdd pmod3p3_lp w=8u l=1u nf=1 mr=1
.ends al55_active_load

* Complementary controls supplied externally
.subckt al55_transmission_gate a b en enb vdd vss
Xn a en b vss nmod3p3_lp w=4u l=1u nf=1 mr=1
Xp a enb b vdd pmod3p3_lp w=8u l=1u nf=1 mr=1
.ends al55_transmission_gate

* Diode-connected vertical PNP units, common substrate
.subckt al55_pnp_ratio_array e1 en sub
Xunit sub sub e1 vpnp1p2_2x_lp
Xbank0 sub sub en vpnp1p2_2x_lp
Xbank1 sub sub en vpnp1p2_2x_lp
Xbank2 sub sub en vpnp1p2_2x_lp
Xbank3 sub sub en vpnp1p2_2x_lp
Xbank4 sub sub en vpnp1p2_2x_lp
Xbank5 sub sub en vpnp1p2_2x_lp
Xbank6 sub sub en vpnp1p2_2x_lp
Xbank7 sub sub en vpnp1p2_2x_lp
.ends al55_pnp_ratio_array

* Upper to lower segment ratio N:1
.subckt al55_resistor_ratio hi tap lo sub
XRtop_0 hi rtop_1 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XRtop_1 rtop_1 rtop_2 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XRtop_2 rtop_2 rtop_3 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XRtop_3 rtop_3 tap sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XRlow tap lo sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
.ends al55_resistor_ratio

* Forward voltage at externally forced current
.subckt al55_ctat_core vbe sub
Xbe sub sub vbe vpnp1p2_2x_lp
.ends al55_ctat_core

* Differential delta-VBE at equal external currents
.subckt al55_ptat_core unit bank sub
Xpair unit bank sub al55_pnp_ratio_array
.ends al55_ptat_core

* Active-low PMOS startup injection, external ready
.subckt al55_startup_cell bias ready vdd sub
Xkick feed ready vdd vdd pmod3p3_lp w=8u l=1u nf=1 mr=1
XRlim_0 feed rlim_1 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XRlim_1 rlim_1 rlim_2 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XRlim_2 rlim_2 rlim_3 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XRlim_3 rlim_3 bias sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
.ends al55_startup_cell

* Low-side string, high bits bypass 1/2/4 units
.subckt al55_trim_resistor hi lo b0 b1 b2 sub
XRbase hi s0 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XR0_0 s0 s1 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
Xbypass0 s0 b0 s1 sub nmod3p3_lp w=4u l=1u nf=1 mr=1
XR1_0 s1 r1_1 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XR1_1 r1_1 s2 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
Xbypass1 s1 b1 s2 sub nmod3p3_lp w=4u l=1u nf=1 mr=1
XR2_0 s2 r2_1 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XR2_1 r2_1 r2_2 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XR2_2 r2_2 r2_3 sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
XR2_3 r2_3 lo sub re_ppo_sab_3t w=0.6u l=20u mr=1 flag_cc=1
Xbypass2 s2 b2 lo sub nmod3p3_lp w=4u l=1u nf=1 mr=1
.ends al55_trim_resistor

"""Five endpoint-reversal-safe aliases;no neural dependency or new geometry."""
SYM={
 'cp19_initial_radial_distortion':('sym_radial_distortion','x20_initial_radial_distortion','x20_final_radial_distortion'),
 'cp19_initial_anion_q4':('sym_anion_Q4','x20_initial_Q4','x20_final_Q4'),
 'cp19_initial_point_voronoi_A3':('sym_site_voronoi_A3','e21_initial_voronoi_A3','e21_final_voronoi_A3'),
 'e21_initial_face_effective_CN':('sym_face_effective_CN','e21_initial_face_effective_CN','e21_final_face_effective_CN'),
 'delta_anion_proxy_CN_3p0':('sym_abs_delta_anion_CN','e21_initial_anion_proxy_CN_3p0','e21_final_anion_proxy_CN_3p0')}
def add_symmetry(data):
    data=data.copy()
    for _,(name,a,b) in SYM.items():data[name]=abs(data[b]-data[a]) if name.startswith('sym_abs') else (data[a]+data[b])/2
    return data

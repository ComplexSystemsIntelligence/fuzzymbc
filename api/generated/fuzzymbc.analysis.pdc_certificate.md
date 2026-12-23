> A posteriori check of a PDC design in the original variables. With mathbf D_ii=mathbf A_i-mathbf B_imathbf K_i and mathbf D_ij=tfrac12[(mathbf A_i-mathbf B_imathbf K_j)+(mathbf A_j-mathbf B_jmathbf K_i)] it evaluates λ_max(mathbf…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.pdc_certificate.html

# fuzzymbc.analysis.pdc_certificate

fuzzymbc.analysis.pdc_certificate(*A_list*, *B_list*, *K*, *P*, *decay=1.0*, *tol=1e-08*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/analysis/lmi.html#pdc_certificate)

A posteriori check of a PDC design in the original variables.

With $\mathbf D_{ii}=\mathbf A_i-\mathbf B_i\mathbf K_i$ and $\mathbf D_{ij}=\tfrac12[(\mathbf A_i-\mathbf B_i\mathbf K_j)+(\mathbf A_j-\mathbf B_j\mathbf K_i)]$ it evaluates $\lambda_{\max}(\mathbf D_{ij}^T\mathbf P\mathbf D_{ij}-\alpha^2\mathbf P)$ for every pair. The design is certified when $\mathbf P\succ0$, the diagonal values are negative and no value exceeds the round-off tolerance `tol` (scaled by $\|\mathbf P\|$).

Returns a dictionary: `ok`, `max_eig` (`(c,c)` array), `worst`, `tolerance`, `P_min_eig` and `P_condition`.

> Block dynamic matrix boldsymbolTheta from step-response coefficients. S[j-1] is the (q× m) response of mathbf y(k+j) to a unit step of mathbf u applied at k. Rows j=H_p1,…,H_p2, columns Δmathbf u(k+l), l=0,…,H_c-1.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.dynamic_matrix.html

# fuzzymbc.control.dynamic_matrix

fuzzymbc.control.dynamic_matrix(*S*, *hp1*, *hp2*, *hc*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/mpc.html#dynamic_matrix)

Block dynamic matrix $\boldsymbol\Theta$ from step-response coefficients.

`S[j-1]` is the $(q\times m)$ response of $\mathbf y(k+j)$ to a unit step of $\mathbf u$ applied at $k$. Rows $j=H_{p1},\dots,H_{p2}$, columns $\Delta\mathbf u(k+l)$, $l=0,\dots,H_c-1$.

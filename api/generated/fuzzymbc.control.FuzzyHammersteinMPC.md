> GPC with a fuzzy Hammerstein model (book Section 5.8). The optimization runs on the intermediate variable v=f(u) of the linear part, so it is a QP; the control signal is recovered by the (exact) inversion u=f^-1(v).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyHammersteinMPC.html

# fuzzymbc.control.FuzzyHammersteinMPC

classfuzzymbc.control.FuzzyHammersteinMPC(*fh*, *hp1=1*, *hp2=10*, *hc=2*, *lam=0.1*, *u_min=None*, *u_max=None*, *du_max=None*, *imc=True*, *filter_coef=0.0*, *scale_lambda=False*, *max_refine=10*, *disturbance='output'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/inverse.html#FuzzyHammersteinMPC)

Bases: `_MPCBase`

GPC with a fuzzy Hammerstein model (book Section 5.8).

The optimization runs on the intermediate variable $v=f(u)$ of the linear part, so it is a QP; the control signal is recovered by the (exact) inversion $u=f^{-1}(v)$. Input bounds map to bounds on $v$ through the monotone $f$; rate constraints are mapped iteratively — the bounds on $v(k+l)$ are recomputed from the previous solution until the input trajectory satisfies them (worst-case constraint refinement). The move suppression is $\lambda=\lambda_0K(u)^2$ (book eq. 5.60) when `scale_lambda`.

## Examples using `fuzzymbc.control.FuzzyHammersteinMPC`

!

[Fuzzy Hammerstein model based predictive control of the water heater (book Example 5.8)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_02_water_heater_fh_mpc.html)

Fuzzy Hammerstein model based predictive control of the water heater (book Example 5.8)

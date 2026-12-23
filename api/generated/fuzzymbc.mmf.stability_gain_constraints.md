> Prior knowledge of the MMF pH model of the book (Example 4.10). For a first-order model y(k+1)=f(u(k),y(k)) with inputs [u, y]: monotonicity: partial f/partial u>0, partial f/partial y>0 in every simplex;

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.stability_gain_constraints.html

# fuzzymbc.mmf.stability_gain_constraints

fuzzymbc.mmf.stability_gain_constraints(*model*, *us*, *ys*, ***, *u_index=0*, *y_index=1*, *monotone_eps=1e-06*, *a_max=0.995*, *gain_margin=0.0*, *gain_constraints=True*, *g_max=100.0*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/mmf.html#stability_gain_constraints)

Prior knowledge of the MMF pH model of the book (Example 4.10).

For a first-order model $y(k+1)=f(u(k),y(k))$ with inputs `[u,y]`:

- monotonicity: $\partial f/\partial u>0$, $\partial f/\partial y>0$ in every simplex;

- stability in the simplices crossed by the steady-state curve `(us,ys)`: $\partial f/\partial y\le a_{\max}<1$;

- static gain $K=g_u/(1-g_y)$ within the range of the slopes of the steady-state curve inside these simplices: $g_u-K_{\min}(1-g_y)\ge0$, $g_u-K_{\max}(1-g_y)\le0$.

## Examples using `fuzzymbc.mmf.stability_gain_constraints`

!

[MMF model of the pH process with prior knowledge (book Example 4.10)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/05_mmf/plot_02_ph_mmf_prior.html)

MMF model of the pH process with prior knowledge (book Example 4.10)

!

[Inverse MMF-model based IMC of the pH process (book Example 5.1)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_01_ph_mmf_imc.html)

Inverse MMF-model based IMC of the pH process (book Example 5.1)

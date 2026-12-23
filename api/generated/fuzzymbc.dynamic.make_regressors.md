> Regressor matrix of a NARX model. Row k holds [y(k-1)^T,…,y(k-n_a)^T, u(k-n_k)^T,…,u(k-n_k-n_b+1)^T] and the target is y(k), for k=ell,…,T-1, ell=max(n_a,n_k+n_b-1).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.make_regressors.html

# fuzzymbc.dynamic.make_regressors

fuzzymbc.dynamic.make_regressors(*y*, *u*, *na*, *nb*, *nk=1*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#make_regressors)

Regressor matrix of a NARX model.

Row $k$ holds $[\mathbf{y}(k-1)^T,\dots,\mathbf{y}(k-n_a)^T,
\mathbf{u}(k-n_k)^T,\dots,\mathbf{u}(k-n_k-n_b+1)^T]$ and the target is $\mathbf{y}(k)$, for $k=\ell,\dots,T-1$, $\ell=\max(n_a,n_k+n_b-1)$.

Returns:

**Phi**(`T` - `lag`, na*q + nb*m) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

**target**(`T` - `lag`, `q`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

**lag**[`int`](https://docs.python.org/3/builtins/functions.html#int)

> Project an (R)LS estimate onto a constraint set (MATLAB consproject). Solves min_boldsymbolθ(boldsymbolθ-boldsymbolθ)^T P^-1(boldsymbolθ-boldsymbolθ) subject to the constraints, i.e.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.project_onto_constraints.html

# fuzzymbc.identify.project_onto_constraints

fuzzymbc.identify.project_onto_constraints(*theta*, *P*, *constraints*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/consequents.html#project_onto_constraints)

Project an (R)LS estimate onto a constraint set (MATLAB `consproject`).

Solves $\min_{\boldsymbol\theta}(\boldsymbol\theta-\hat{\boldsymbol\theta})^T
\mathbf{P}^{-1}(\boldsymbol\theta-\hat{\boldsymbol\theta})$ subject to the constraints, i.e. finds the constrained parameters that are most likely given the covariance of the unconstrained estimate. With equality constraints only, the solution is explicit: $\boldsymbol\theta=\hat{\boldsymbol\theta}-\mathbf{P}\mathbf{L}^T
(\mathbf{L}\mathbf{P}\mathbf{L}^T)^{-1}(\mathbf{L}\hat{\boldsymbol\theta}-\mathbf{c})$.

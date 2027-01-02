# Sampling Sequences of Dominated and Nondominated Points

``` r

library(moocore)
library(ggplot2)
```

This example illustrates how to sample sequences of multi-dimensional
points with various dominance properties using
[`generate_sequence()`](https://multi-objective.github.io/moocore/r/reference/generate_sequence.md).

First we define a few functions useful for plotting.

(show plotting code)

``` r

library(htmltools)
library(viridisLite)
library(plotly, warn.conflicts = FALSE)

# Plot a sequence in 2D. Points are coloured according to their Pareto rank.
plot_sequence_2d <- function(points, title, show_index = TRUE,
                             show_circle = FALSE)
{
  ranks <- pareto_rank(points)
  n_ranks <- max(ranks)
  df <- data.frame(x = points[, 1L], y = points[, 2L], rank = factor(ranks),
    index = seq_len(nrow(points)))
  p <- ggplot(df, aes(x = x, y = y, colour = rank)) +
    geom_point(size = 2) +
    scale_colour_manual(values = viridis(n_ranks), guide = "none") +
    theme_minimal() +
    theme(panel.grid.minor = element_blank()) +
    labs(x = "X", y = "Y", title = title)
  if (show_index)
    p <- p + geom_text(aes(label = index), hjust = -0.3, vjust = -0.3,
      colour = "black", size = 3)
  if (show_circle) {
    radius <- if (max(points) <= 1) 1 else 2^31
    theta <- seq(0, pi / 2, length.out = 100L)
    p <- p + geom_path(data = data.frame(x = radius * cos(theta),
                                         y = radius * sin(theta)),
                       aes(x = x, y = y), inherit.aes = FALSE,
                       linetype = "dashed", linewidth = 0.8)
  }
  if (min(points) >= 0 && max(points) <= 1)
    p <- p + coord_cartesian(xlim = c(0, 1.05), ylim = c(0, 1.05))
  p
}

plot_3d <- function(what, x, title, rank = FALSE, show_index = FALSE) {
  p <- plot_ly()

  if (what == "simplex") {
    x_s <- diag(3)
    p <- p %>% add_trace(
      type = "mesh3d",
      x = x_s[, 1L], y = x_s[, 2L], z = x_s[, 3L],
      i = 0, j = 1, k = 2,
      color = "cyan", opacity = 0.2, flatshading = TRUE,
      name = "Simplex", hoverinfo = "none"
    )
  } else if (what %in% c("concave", "convex")) {
    n_grid <- 50
    phi <- seq(0, pi / 2, length.out = n_grid)
    theta <- seq(0, pi / 2, length.out = n_grid)
    grid <- expand.grid(phi = phi, theta = theta)
    x_s <- matrix(sin(grid$phi) * cos(grid$theta), nrow = n_grid)
    y_s <- matrix(sin(grid$phi) * sin(grid$theta), nrow = n_grid)
    z_s <- matrix(cos(grid$phi), nrow = n_grid)
    if (what == "convex") {
      x_s <- 1 - x_s
      y_s <- 1 - y_s
      z_s <- 1 - z_s
    }
    p <- p %>% add_surface(
      x = x_s, y = y_s, z = z_s,
      colorscale = list(c(0, "cyan"), c(1, "cyan")),
      opacity = 0.2, showscale = FALSE
    )
  }

  if (rank) {
    ranks <- pareto_rank(x)
    color <- viridis(max(ranks))[ranks]
    text <- seq_len(nrow(x))
  } else {
    color <- "blue"
    text <- NULL
  }
  p <- p %>% add_trace(
    type = "scatter3d",
    mode = if (show_index) "markers+text" else "markers",
    x = x[, 1L], y = x[, 2L], z = x[, 3L],
    text = text, textposition = "top center",
    marker = list(size = 2, color = color)
  )

  limits <- if (max(x) <= 1) c(0, 1) else range(x)
  p %>% layout(
    title = title,
    scene = list(
      xaxis = list(title = "X", range = limits),
      yaxis = list(title = "Y", range = limits),
      zaxis = list(title = "Z", range = limits),
      camera = list(eye = list(x = 1.2, y = 1.2, z = 0.8))
    ),
    margin = list(l = 0, r = 0, b = 0, t = 40),
    showlegend = FALSE
  )
}

plotly_generate_sequence_3d <- function(what, n, method, seed,
                                        show_index = FALSE) {
  plot_3d(what, generate_sequence(n, 3, method, seed = seed),
    title = paste0('method="', method, '"'), rank = TRUE,
    show_index = show_index)
}

plotly_side_by_side <- function(fig1, fig2, height = "500px") {
  browsable(
    tags$div(style = "display:flex; justify-content: space-between;",
      tags$div(style = sprintf("width:49%%; height:%s;", height),
        plotly::as_widget(fig1)),
      tags$div(style = sprintf("width:49%%; height:%s;", height),
        plotly::as_widget(fig2))))
}
```

## Sequences in 2D

First, we plot completely ordered sequences. We use different seeds to
get different sequences. Points are coloured according to their Pareto
rank, with lower ranks having darker colours. In these two sequences,
each point has a different colour (rank) from the rest.

``` r

n <- 10
methods <- c("each-dominates-previous", "each-dominates-next")
for (i in seq_along(methods)) {
  points <- generate_sequence(n, 2, method = methods[i], seed = 41 + i)
  print(plot_sequence_2d(points, title = paste0('method="', methods[i], '"')))
}
```

![](generate_sequence_files/figure-html/sequence_2d_ordered-1.png)![](generate_sequence_files/figure-html/sequence_2d_ordered-2.png)

Random sequences sampled in the unit hypercube or the unit hypersphere.

``` r

n <- 10
for (method in c("cube", "sphere")) {
  for (ndsort in c(1, 0, -1)) {
    points <- generate_sequence(n, 2, method = method, ndsort = ndsort,
      seed = 42)
    print(plot_sequence_2d(points,
      title = paste0('method="', method, '", ndsort=', ndsort),
      show_circle = (method == "sphere")))
  }
}
```

![](generate_sequence_files/figure-html/sequence_2d_random-1.png)![](generate_sequence_files/figure-html/sequence_2d_random-2.png)![](generate_sequence_files/figure-html/sequence_2d_random-3.png)![](generate_sequence_files/figure-html/sequence_2d_random-4.png)![](generate_sequence_files/figure-html/sequence_2d_random-5.png)![](generate_sequence_files/figure-html/sequence_2d_random-6.png)

Naive sampling within the hypersphere produces a bias towards the
origin.

``` r

n <- 200
points <- generate_sequence(n, 2, method = "sphere", seed = 42)
print(plot_sequence_2d(points, title = 'method="sphere"', show_circle = TRUE,
  show_index = FALSE))

# Naive
set.seed(42)
points <- matrix(abs(rnorm(n * 2)), n, 2)
points <- points / sqrt(rowSums(points^2))
points <- points * runif(n)
print(plot_sequence_2d(points, title = "Naive", show_circle = TRUE,
  show_index = FALSE))
```

![](generate_sequence_files/figure-html/sequence_2d_naive_sphere-1.png)![](generate_sequence_files/figure-html/sequence_2d_naive_sphere-2.png)

Generate the analytic sequence proposed by Glasmachers
([2017](#ref-Gla2017fast)).

``` r

n <- 15
method <- "glas2017"
for (c_value in c(0.5, 1, 2)) {
  points <- generate_sequence(n, 2, method = method, c_value = c_value,
    seed = 42)
  print(plot_sequence_2d(points,
    title = paste0('method="', method, '", c_value=', c_value)))
}
```

![](generate_sequence_files/figure-html/sequence_2d_glas2017-1.png)![](generate_sequence_files/figure-html/sequence_2d_glas2017-2.png)![](generate_sequence_files/figure-html/sequence_2d_glas2017-3.png)

## Sequences in integer space

We can also generate points in integer space.

``` r

n <- 10
for (i in seq_along(methods)) {
  points <- generate_sequence(n, 2, method = methods[i], seed = 41 + i,
    integer = TRUE)
  print(plot_sequence_2d(points, title = paste0('method="', methods[i], '"')))
}
```

![](generate_sequence_files/figure-html/sequence_2d_int_ordered-1.png)![](generate_sequence_files/figure-html/sequence_2d_int_ordered-2.png)

``` r

for (method in c("cube", "sphere")) {
  for (ndsort in c(1, 0, -1)) {
    points <- generate_sequence(n, 2, method = method, ndsort = ndsort,
      seed = 42, integer = TRUE)
    print(plot_sequence_2d(points,
      title = paste0('method="', method, '", ndsort=', ndsort),
      show_circle = (method == "sphere")))
  }
}
```

![](generate_sequence_files/figure-html/sequence_2d_int_random-1.png)![](generate_sequence_files/figure-html/sequence_2d_int_random-2.png)![](generate_sequence_files/figure-html/sequence_2d_int_random-3.png)![](generate_sequence_files/figure-html/sequence_2d_int_random-4.png)![](generate_sequence_files/figure-html/sequence_2d_int_random-5.png)![](generate_sequence_files/figure-html/sequence_2d_int_random-6.png)

``` r

n <- 15
method <- "glas2017"
for (c_value in c(0.5, 1, 2)) {
  points <- generate_sequence(n, 2, method = method, c_value = c_value,
    seed = 42, integer = TRUE)
  print(plot_sequence_2d(points,
    title = paste0('method="', method, '", c_value=', c_value)))
}
```

![](generate_sequence_files/figure-html/sequence_2d_int_glas2017-1.png)![](generate_sequence_files/figure-html/sequence_2d_int_glas2017-2.png)![](generate_sequence_files/figure-html/sequence_2d_int_glas2017-3.png)

## Sequences in 3D

Completely ordered sequences. We use different seeds to get different
sequences. Points are coloured according to their Pareto rank, with
lower ranks having darker colours. In these two sequences, each point
has a different colour (rank) from the rest.

``` r

n <- 10
fig1 <- plotly_generate_sequence_3d("simplex", n,
  method = "each-dominates-previous", seed = 42, show_index = TRUE)
fig2 <- plotly_generate_sequence_3d("simplex", n,
  method = "each-dominates-next", seed = 43, show_index = TRUE)
plotly_side_by_side(fig1, fig2)
```

Random sequences sampled in the unit hypercube or the unit hypersphere.
If you hover over a point, a tooltip shows the coordinates of the point.

``` r

n <- 100
fig1 <- plotly_generate_sequence_3d("concave", n, method = "cube", seed = 42)
fig2 <- plotly_generate_sequence_3d("concave", n, method = "sphere", seed = 42)
plotly_side_by_side(fig1, fig2)
```

Generate the analytic sequence proposed by Glasmachers
([2017](#ref-Gla2017fast)).

``` r

n <- 100
method <- "glas2017"
c_value <- 0.5
fig1 <- plot_3d("simplex",
  generate_sequence(n, 3, method, seed = 42, c_value = c_value),
  title = paste0('method="', method, '", c_value=', c_value), rank = TRUE)
c_value <- 1.5
fig2 <- plot_3d("simplex",
  generate_sequence(n, 3, method, seed = 42, c_value = c_value),
  title = paste0('method="', method, '", c_value=', c_value), rank = TRUE)
plotly_side_by_side(fig1, fig2)
```

## References

Glasmachers, T. 2017. “A Fast Incremental BSP Tree Archive for
Non-Dominated Points.” In *Evolutionary Multi-Criterion Optimization,
EMO 2017*, edited by Heike Trautmann, Günther Rudolph, Kathrin Klamroth,
et al., vol. 10173. Lecture Notes in Computer Science. Springer
International Publishing.
<https://doi.org/10.1007/978-3-319-54157-0_18>.

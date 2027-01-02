test_that("generate_ndset", {
  n <- 10L
  one <- rep(1, n)
  expect_ndset <- function(points) {
    expect_false(any_dominated(points))
    expect_true(all(points >= 0 & points <= 1))
  }
  expect_cliff_pair_norms <- function(points, complement = FALSE) {
    for (i in seq_len(ncol(points) %/% 2L)) {
      cols <- (2L * i - 1L):(2L * i)
      pair <- points[, cols]
      if (complement) {
        pair <- 1 - pair
      }
      expect_equal(rowSums(pair^2), rep(1, nrow(points)))
    }
  }

  for (dim in seq(2, 8)) {
    seed <- sample.int(2^31, size = 1L)
    points <- generate_ndset(n, dim, "simplex", seed = seed)
    expect_equal(points, generate_ndset(n, dim, "L", seed = seed))
    expect_equal(points, generate_ndset(n, dim, "linear", seed = seed))
    expect_ndset(points)
    expect_equal(rowSums(points), one)
    points <- generate_ndset(n, dim, "inverted-simplex", seed = seed)
    expect_equal(points, generate_ndset(n, dim, "inverted-linear", seed = seed))
    expect_ndset(points)
    expect_equal(rowSums(1 - points), one)
    points <- generate_ndset(n, dim, "concave-sphere", seed = seed)
    expect_equal(points, generate_ndset(n, dim, "sphere", seed = seed))
    expect_equal(points, generate_ndset(n, dim, "C", seed = seed))
    expect_ndset(points)
    expect_equal(rowSums(points**2), one)
    points <- generate_ndset(n, dim, "convex-sphere", seed = seed)
    expect_equal(points, generate_ndset(n, dim, "X", seed = seed))
    expect_ndset(points)
    expect_equal(rowSums((1 - points)**2), one)
    points <- generate_ndset(n, dim, "concave-simplex")
    expect_ndset(points)
    expect_equal(rowSums(sqrt(1 - points)), one)
    points <- generate_ndset(n, dim, "convex-simplex")
    expect_ndset(points)
    expect_equal(rowSums(sqrt(points)), one)
    if (dim >= 3) {
      points <- generate_ndset(n, dim, "concave-cliff")
      expect_ndset(points)
      expect_cliff_pair_norms(points)
      points <- generate_ndset(n, dim, "convex-cliff")
      expect_ndset(points)
      expect_cliff_pair_norms(points, complement = TRUE)
    }
  }

  expect_error(generate_ndset(n, 2L, "concave-cliff"),
    "requires at least 3 dimensions")
  expect_error(generate_ndset(n, 2L, "convex-cliff"),
    "requires at least 3 dimensions")
})

test_that("generate_ndset unknown method", {
  expect_error(generate_ndset(5L, 3L, "foo"), "unknown method=foo")
})

test_that("generate_sequence", {
  n <- 20L
  for (dim in seq(1, 5)) {
    seed <- sample.int(2^31, size = 1L)
    for (method in c("cube", "sphere")) {
      x <- generate_sequence(n, dim, method, seed = seed)
      expect_equal(dim(x), c(n, dim))
      expect_true(all(x > 0 & x < 1))
      expect_identical(x, generate_sequence(n, dim, method, seed = seed))
      expect_false(identical(x, generate_sequence(n, dim, method, seed = seed + 1L)))
      if (method == "sphere")
        expect_true(all(rowSums(x^2) < 1))
      expect_false(is.unsorted(pareto_rank(
        generate_sequence(n, dim, method, seed = seed, ndsort = 1))))
      expect_false(is.unsorted(rev(pareto_rank(
        generate_sequence(n, dim, method, seed = seed, ndsort = -1)))))
      y <- generate_sequence(n, dim, method, seed = seed, integer = TRUE)
      expect_equal(y, trunc(x * 2^31))
      expect_true(all(y >= 0 & y <= 2^31))
    }
  }

  x <- generate_sequence(n, 3L, "sphere", seed = 42, r_min = 0.5)
  expect_true(all(rowSums(x^2) >= 0.5^2 - 1e-12))
  expect_true(all(rowSums(x^2) <= 1))

  for (dim in seq(2, 5)) {
    x <- generate_sequence(n, dim, "each-dominates-previous", seed = 42)
    expect_equal(pareto_rank(x), rev(seq_len(n)))
    expect_false(is.unsorted(rev(x[, 1L])))
    x <- generate_sequence(n, dim, "each-dominates-next", seed = 42)
    expect_equal(pareto_rank(x), seq_len(n))
    # n = 1 must still return a matrix.
    expect_equal(dim(generate_sequence(1L, dim, "each-dominates-next", seed = 42)), c(1L, dim))
  }

  for (c_value in c(0.5, 1, 2)) {
    for (dim in 2:4) {
      x <- generate_sequence(n, dim, "glas2017", seed = 42, c_value = c_value)
      expect_equal(dim(x), c(n, dim))
    }
  }
  x <- generate_sequence(n, 3L, "glas2017", seed = 42)
  expect_identical(x, generate_sequence(n, 3L, "glas2017", seed = 42))
  # Every point marked dominated (D_k = 1) is shifted by n / k in all
  # dimensions, so row means identify them.
  x <- generate_sequence(11L, 3L, "glas2017", seed = 1)
  expect_equal(sum(abs(rowMeans(x)) > 1e-8), 5L)
  x <- generate_sequence(n, 2L, "glas2017", seed = 1, c_value = 1e6)
  expect_equal(which(abs(rowMeans(x)) > 1e-8), 1:10)

  # Repeat the sequence.
  x <- generate_sequence(5L, 2L, "cube", seed = 42)
  y <- generate_sequence(5L, 2L, "cube", seed = 42, n_rep = 11L)
  expect_equal(dim(y), c(11L, 2L))
  expect_equal(y, x[c(1:5, 1:5, 1), ])
  expect_equal(generate_sequence(5L, 2L, "cube", seed = 42, n_rep = 6L)[6L, ], x[1L, ])

  # Errors
  expect_error(generate_sequence(5L, 2L, "foo"), "unknown method=foo")
  expect_error(generate_sequence(5L, 2L, "cube", n_rep = 5L), "must be larger than")
  expect_error(generate_sequence(5L, 2L, "cube", n_rep = 3L), "must be larger than")
  for (method in c("each-dominates-previous", "each-dominates-next", "glas2017")) {
    expect_error(generate_sequence(5L, 2L, method, ndsort = 1L), "does not make sense")
    expect_error(generate_sequence(5L, 2L, method, ndsort = -1L), "does not make sense")
  }
})

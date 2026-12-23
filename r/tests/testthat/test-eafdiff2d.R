## FIXME: We need smaller data!
test_that("eafdiff2d", {
  test_eafdiff <- function(a, b, maximise = FALSE, rectangles = FALSE, ...) {
    A1 <- read_datasets(file.path(system.file(package = "moocore"), "extdata", a))
    A2 <- read_datasets(file.path(system.file(package = "moocore"), "extdata", b))
    minmax <- ""
    if (any(maximise)) {
      minmax <- paste0("-",
        paste0(ifelse(maximise, "max", "min"), collapse = "-"))
      A1[, which(maximise)] <- -A1[, which(maximise)]
      A2[, which(maximise)] <- -A2[, which(maximise)]
    }
    # FIXME: It would be much faster to just test the case maximise=FALSE
    # against the snapshot then test that all possible maximise variants are
    # equivalent to maximise=FALSE after negating the appropriate columns.
    a <- tools::file_path_sans_ext(basename(a))
    b <- tools::file_path_sans_ext(basename(b))
    res <- as.data.frame(eafdiff(A1, A2, maximise = maximise, ...))
    expect_true(all(is_wholenumber(res[, ncol(res)])))
    # If we do not save the last column as integer we get spurious differences.
    res[, ncol(res)] <- as.integer(round(res[, ncol(res)]))

    expect_snapshot_csv_xz(paste0("eafdiff-", a, "-", b, minmax, ifelse(rectangles, "-rect", "")),
      res)
  }
  test_eafdiff("wrots_l10w100_dat", "wrots_l100w10_dat")
  test_eafdiff("wrots_l10w100_dat", "wrots_l100w10_dat", maximise = c(TRUE, FALSE))
  test_eafdiff("wrots_l10w100_dat", "wrots_l100w10_dat", maximise = c(FALSE, TRUE))
  test_eafdiff("wrots_l10w100_dat", "wrots_l100w10_dat", maximise = c(TRUE, TRUE))
  test_eafdiff("tpls.xz", "rest.xz")
  test_eafdiff("ALG_1_dat.xz", "ALG_2_dat.xz")
})

test_that("EAF differences separate polygons by the set that attains them", {
  x <- rbind(c(1, 3), c(3, 1))
  y <- rbind(c(2, 2))
  polygons <- compute_eafdiff_call(x, y, 2L, 1L, intervals = 1L, ret = "polygons")

  # Only x attains the two unbounded strips. Only y attains the central square.
  left <- rbind(
    c(1, Inf), c(1, 3), c(2, 3), c(2, Inf), c(NA, NA),
    c(3, 2), c(3, 1), c(Inf, 1), c(Inf, 2), c(NA, NA)
  )
  right <- rbind(c(2, 3), c(2, 2), c(3, 2), c(3, 3), c(NA, NA))
  expect_equal(polygons$left, structure(left, col = c(2, 2)))
  expect_equal(polygons$right, structure(right, col = 2))
})

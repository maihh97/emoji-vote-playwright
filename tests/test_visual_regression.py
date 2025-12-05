import os
from pathlib import Path
from playwright.sync_api import Page, expect
from PIL import Image, ImageChops, ImageStat

class VisualDiffError(Exception):
    """Raised when images cannot be compared (missing/corrupt/incompatible)."""

def compare_images(baseline_path: str, actual_path: str, diff_out_path: str | None, tolerance: float = 0.0) -> float:
    """
    Compare two images and return an RMSE score in [0..1].
    0.0 means identical. Higher values mean more difference.

    Raises VisualDiffError with a helpful message if images cannot be opened or processed.
    Saves a diff image to diff_out_path if rmse > tolerance and a path is provided.
    """
    baseline_p = Path(baseline_path)
    actual_p   = Path(actual_path)

    # Basic file existence and non-empty checks
    if not baseline_p.exists():
        raise VisualDiffError(f"Baseline not found: {baseline_p}")
    if not actual_p.exists():
        raise VisualDiffError(f"Actual screenshot not found: {actual_p}")
    if baseline_p.stat().st_size == 0:
        raise VisualDiffError(f"Baseline image is empty: {baseline_p}")
    if actual_p.stat().st_size == 0:
        raise VisualDiffError(f"Actual image is empty: {actual_p}")

    try:
        baseline = Image.open(baseline_p).convert("RGBA")
        actual   = Image.open(actual_p).convert("RGBA")
    except Exception as e:
        raise VisualDiffError(f"Failed to open images: {e}")

    # Normalize sizes to avoid small dimension drift (fonts/AA across OS)
    if actual.size != baseline.size:
        try:
            actual = actual.resize(baseline.size)
        except Exception as e:
            raise VisualDiffError(f"Failed to resize actual image: {e}")

    # Compute difference
    try:
        diff = ImageChops.difference(baseline, actual)
        stat = ImageStat.Stat(diff)
    except Exception as e:
        raise VisualDiffError(f"Failed to compute image difference: {e}")

    # Root-mean-square error across RGBA channels normalized to [0..1]
    rmse = sum((s / 255.0) ** 2 for s in stat.rms) / len(stat.rms)

    # Save a visual diff if requested and beyond tolerance
    if rmse > tolerance and diff_out_path:
        try:
            Path(diff_out_path).parent.mkdir(parents=True, exist_ok=True)
            diff.save(diff_out_path)
        except Exception as e:
            # Don’t fail the test just because we couldn’t save the diff image
            print(f"[visual-diff] Warning: could not save diff image: {e}")

    return rmse

UPDATE    = os.environ.get("UPDATE_SNAPSHOTS", "0") == "1"
TOLERANCE = float(os.environ.get("VISUAL_TOLERANCE", "0.01"))

def test_votes_section_visual(page: Page, reset):
    # Ensure deterministic UI state
    reset()
    section = page.locator(".votes")
    expect(section).to_be_visible()

    # Prepare baseline folder
    baseline_dir = Path("tests/baseline")
    baseline_dir.mkdir(parents=True, exist_ok=True)

    # Per-browser baselines (Chromium default; also supports Firefox/WebKit)
    browser_name = getattr(page.context.browser, "name", "chromium")
    baseline = baseline_dir / f"votes_{browser_name}.png"
    actual   = baseline_dir / f"votes_{browser_name}.actual.png"
    diff_out = baseline_dir / f"votes_{browser_name}.diff.png"

    # Capture the element screenshot
    section.screenshot(path=str(actual))

    # Initialize or refresh baseline
    if UPDATE or not baseline.exists():
        if baseline.exists():
            baseline.unlink()
        actual.rename(baseline)
        # Helpful log
        print(f"[visual-regression] Baseline updated: {baseline}")
        return

    # Compare against baseline
    try:
        rmse = compare_images(str(baseline), str(actual), str(diff_out), tolerance=TOLERANCE)
    except VisualDiffError as e:
        raise AssertionError(
            f"Visual comparison failed: {e}\n"
            f"Baseline: {baseline}\nActual: {actual}\nDiff (if any): {diff_out}"
        )

    assert rmse <= TOLERANCE, (
        f"Visual regression detected (rmse={rmse:.4f} > tolerance={TOLERANCE}). "
        f"See diff: {diff_out}"
    )
    

def test_counters_section_visual(page: Page, reset):
    """
    Visual snapshot of the entire counters block:
    <section class="counters"> ... </section>
    """
    # Ensure deterministic UI state
    reset()

    counters = page.locator(".counters")
    expect(counters).to_be_visible()

    # Guard against empty/zero-size screenshots
    box = counters.bounding_box()
    assert box and box["width"] > 1 and box["height"] > 1, "Counters section has zero size; check CSS/visibility."

    # Prepare baseline folder
    baseline_dir = Path("tests/baseline")
    baseline_dir.mkdir(parents=True, exist_ok=True)

    # Per-browser baselines (chromium/firefox/webkit)
    browser_name = getattr(page.context.browser, "name", "chromium")
    baseline = baseline_dir / f"counters_{browser_name}.png"
    actual   = baseline_dir / f"counters_{browser_name}.actual.png"
    diff_out = baseline_dir / f"counters_{browser_name}.diff.png"

    # Capture the element screenshot
    counters.screenshot(path=str(actual))

    # Initialize or refresh baseline
    if UPDATE or not baseline.exists():
        if baseline.exists():
            baseline.unlink()
        actual.rename(baseline)
        print(f"[visual-regression] Baseline updated: {baseline}")
        return

    # Compare against baseline
    try:
        rmse = compare_images(str(baseline), str(actual), str(diff_out), tolerance=TOLERANCE)
    except VisualDiffError as e:
        raise AssertionError(
            f"Visual comparison failed: {e}\n"
            f"Baseline: {baseline}\nActual: {actual}\nDiff (if any): {diff_out}"
        )

    assert rmse <= TOLERANCE, (
        f"Counters visual regression (rmse={rmse:.4f} > tolerance={TOLERANCE}). "
        f"See diff: {diff_out}"
    )

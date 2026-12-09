"""Tests for post_comment.py: the PR comment text the GitHub Action posts."""

from docs_impact.workflow.post_comment import MARKER, MAX_LENGTH, build_body


def test_comment_is_the_review_file_with_a_marker(tmp_path):
    review = tmp_path / "branch.md"
    review.write_text("# Docs impact review\n\nNo documentation updates needed.")

    body = build_body(review, "https://example.test/run/1")

    assert body.startswith(MARKER)  # lets the next run find and update it
    assert "No documentation updates needed." in body
    assert "https://example.test/run/1" in body
    assert "docs-impact-apply" in body


def test_missing_review_file_still_posts_an_explanation(tmp_path):
    body = build_body(tmp_path / "missing.md", "https://example.test/run/1")
    assert "didn't produce a review" in body


def test_very_long_reviews_are_truncated(tmp_path):
    review = tmp_path / "big.md"
    review.write_text("x" * (MAX_LENGTH + 5000))
    body = build_body(review, "https://example.test/run/1")
    assert len(body) < 65_536
    assert "Truncated" in body

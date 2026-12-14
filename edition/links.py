"""Validate external destinations in the generated reading and print editions."""

from urllib.parse import urlsplit

from notebook import LICENSE, RECORDING, REPO, SCORE, SITE, YOUTUBE


def check_destination(address):
    """Allow only HTTPS links to the book, film, repository and credited sources."""
    target = urlsplit(address)
    if address in (LICENSE, RECORDING, SCORE, YOUTUBE):
        return
    if target.scheme == 'https' and target.netloc == urlsplit(SITE).netloc:
        return
    if address == REPO or address.startswith(REPO + '/'):
        return
    raise ValueError('Unexpected external destination in the edition')

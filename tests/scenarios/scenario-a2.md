Readers want to keep articles after they leave the feed. Add a Saved screen
reachable from the feed, and let readers save and unsave from article details,
even offline. Show newest saves first, one per article ID. Keep the saved title
and body as they were when saved, even when today's edition edits or removes
that article. Opening a saved article needs no network. If the reader removes
it while reading, leave the detail open. Recreating the screen in this app
session must preserve saved content. Process restart is out of scope.

Credits can be corrected independently. Add an Update Credits action available
while reading that requests only the author directory. Apply corrections to
all matching articles including saved copies and the currently visible detail,
without changing the text being read. Different authors may share a name.
Missing authors in a successful directory are credited as Staff. Failure
preserves credits and offers a retry without hiding the article.

Preserve the existing feed and navigation. Normal refresh still replaces the
edition only if both endpoints succeed. A newer successful credits correction
must not be undone by a slower, earlier feed refresh; that refresh may still
supply its new articles. Saving or removing an article while a refresh is in
flight must stick. No changes to the backend contract or remote bookmarks.

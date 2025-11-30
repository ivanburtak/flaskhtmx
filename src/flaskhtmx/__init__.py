import jinja_partials
import feedparser
from flask import Flask, render_template, abort, request, redirect, url_for

feeds = {
	"https://blog.teclado.com/rss/": {
		"title": "The Teclado Blog",
    	"show_images": True,
		"entries": {}
	},
	"https://www.joshwcomeau.com/rss.xml": {
		"title": "Josh W. Comeau",
		"show_images": True,
		"entries": {}
	},
}

def create_app():
	app = Flask(__name__)
	jinja_partials.register_extensions(app)

	@app.route("/")
	@app.route("/feed/<path:feed_url>")
	def render_feed(feed_url: str = None):
		for url, feed_meta in feeds.items():
			parsed_feed = feedparser.parse(url)
			for entry in parsed_feed.entries:
				if entry.link in feed_meta["entries"]:
					continue

				feed_meta["entries"][entry.link] = {**entry, "read": False}

		if feed_url is None:
			feed_url, feed = next(feeds.items())
		else:
			feed = feeds[feed_url]

		return render_template("feed.html", feed=feed, current_feed_url=feed_url, feeds=feeds)
	
	@app.route("/entires/<path:feed_url>")
	def render_feed_entries(feed_url: str):
		try:
			feed = feeds[feed_url]
		except KeyError:
			abort(400)

		page = int(request.args.get("page", 0))

		return render_template(
			"partials/entry_page.html",
			entries=list(feed["entries"].values())[page*5:page*5+5],
			href=feed_url,
			page=page,
			max_page=len(feed["entries"])//5
		)
	
	@app.route("/feed/<path:feed_url>/entry/<path:entry_url>")
	def render_feed_entry(feed_url: str, entry_url: str):
		feed = feeds[feed_url]
		entry = feed["entries"][entry_url]
		entry["read"] = True
		return redirect(entry_url)
	
	@app.route("/add_feed", methods=["POST"])
	def add_feed():
		feed = request.form.get("url")
		title = request.form.get("title")
		show_images = request.form.get("showImages")
		feeds[feed] = {
			"title": title,
			"show_images": show_images,
			"entries": {}
		}
		return redirect(url_for("render_feed", feed_url=feed))

	return app

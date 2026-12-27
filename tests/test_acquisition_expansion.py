"""Bounded offline checks of expanded scraping checkpoint and retry behavior."""
import csv
import json
from types import SimpleNamespace

import requests

from acquisition import scraper


def test_resume_checkpoint(tmp_path, monkeypatch):
    def html(i, next_page=""):
        return f"""<div class="lk-card">
        <a class="lk-card-link" href="/annonces/immobilier/Vente-Appartement-Alger-{i}-1.html"></a>
        <div class="lk-card-price">10 000 000 DA</div><div class="lk-card-facts">100 m² 3 pièces</div>
        <div class="lk-card-loc">Alger Centre, Alger</div><div class="lk-card-title">Appartement</div>
        <div class="lk-card-tag">Vente</div></div>{next_page}"""
    pages={scraper.START:html(100,'<div class="pagination"><a href="/annonces/immobilier/bien-P2">2</a></div>'),
           scraper.START+"bien-P2":html(101)}
    monkeypatch.setattr(scraper.Crawler,"check_policy",lambda self:"User-agent: *\nAllow: /")
    monkeypatch.setattr(scraper.Crawler,"get",lambda self,url:SimpleNamespace(content=pages[url].encode()))
    assert scraper.collect(10,1,3,tmp_path,cards_only=True,sale_only=True)
    folder=next(tmp_path.iterdir())
    assert json.loads((folder/"checkpoint.json").read_text())["next_url"].endswith("bien-P2")
    assert scraper.collect(10,2,3,tmp_path,cards_only=True,sale_only=True,resume=folder)
    with (folder/"listings.csv").open(encoding="utf-8-sig") as stream:
        rows=list(csv.DictReader(stream))
    assert {row["listing_id"] for row in rows}=={"100","101"}


def test_transient_retry_respects_delay(monkeypatch):
    attempts=[]
    waits=[]
    def request(self,url,check_robots):
        attempts.append(url)
        if len(attempts)==1:
            raise requests.Timeout()
        return "ok"
    monkeypatch.setattr(scraper.Crawler,"_get_once",request)
    monkeypatch.setattr(scraper.time,"sleep",waits.append)
    crawler=scraper.Crawler(3)
    try:
        assert crawler.get(scraper.START)=="ok"
        assert len(attempts)==2 and waits==[3]
    finally:
        crawler.close()

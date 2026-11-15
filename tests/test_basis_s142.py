"""S142 (Serhat 15 Kas 21:44): maç kartının üst kısmı kısa — maç satırı varken maç öncesi durum haberi yok; takım notu yalnız oyuncunun adı geçiyorsa, bir kez."""
import json
import os
import shutil
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = r"""
const s=require('fs').readFileSync(process.argv[1],'utf8');const i=s.indexOf('const BASIS');const j=s.indexOf('// F34',i);
const esc=x=>String(x),BLAB={game:'The game'},D={espnId:{}},WHEN=x=>x;
const BASIS=eval('('+s.slice(i,j).replace(/^const BASIS = /,'').replace(/;\s*$/,'')+')');
const out={
 powell: BASIS({b:{t:'game',x:'Nov 14 @ MIN',n:"Powell (back) is available for Saturday's game against the Timberwolves."},tt:'Tobe Awaka, Jalen Smith and Nic Claxton all sat the win. Caleb Wilson remains out.',to:'CHI'},'Norman Powell'),
 huerter: BASIS({b:{t:'game',x:'g'},tt:'Robinson left with a thigh injury and did not return to the game. Huerter took his minutes and more.',to:'DET'},'Kevin Huerter'),
 news: BASIS({b:{t:'news',x:'n',n:'Powell is available for Saturday.'}},'Norman Powell')};
console.log(JSON.stringify(out));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="node yok")
def test_basis_short():
    o = json.loads(subprocess.run(["node", "-e", JS, os.path.join(ROOT, "site", "template.html")], capture_output=True, text=True, check=True).stdout)
    assert "available" not in o["powell"] and "CHI" not in o["powell"]           # durum haberi ve adı geçmeyen takım notu yok
    assert o["huerter"].count("Robinson left") == 1 and "<details" in o["huerter"]  # takım notu bir kez, kalanı açılınca
    assert "available" in o["news"]                                               # maç değil haber kartında haber kalır

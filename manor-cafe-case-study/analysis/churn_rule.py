"""Rule-based churn-intent detector (EN + TR). Only explicit statements by the reviewer about themselves."""
import re
DEFINITE = [
 r"\b(?:i(?:'m| am)?|we)\s+(?:have\s+)?(?:just\s+)?(?:uninstall(?:ed|ing)|delet(?:ed|ing)|quit|stopped playing|gave up|deleting)\b",
 r"\b(?:uninstall(?:ed)?|deleted)\s+(?:it|the (?:game|app)|this (?:game|app))\b",
 r"\bi quit\b", r"\b(?:have|has|had)\s+stop(?:ped)? playing\b", r"(?:^|[.!?]\s*)uninstall\W*$", r"\b(?:i'?m|am)\s+deleting\b", r"(?:^|[.!?]\s*)deleting the (?:game|app)\b",
 r"\bhad to delete\b", r"\bmoved to (?:playing )?(?:a )?(?:different|another|other)\b", r"\bthat'?s as far as i go\b", r"\bi'?ve been gon", r"\b(?:officially|immediately|quickly)\s+uninstall", r"\b(?:bye|goodbye)\b\W*$",
 r"\bno longer play", r"\bdon'?t play (?:it )?anymore\b", r"\bnot play(?:ing)? (?:it )?anymore\b",
 r"\b(?:oyunu|uygulamayı)\s+(?:sildim|kaldırdım|bıraktım|silmek zorunda kaldım)", r"\b(?:sildim|bıraktım|siliyorum)\b", r"\bartık oynamıyorum\b",
]
POSSIBLE = [
 r"\b(?:will|gonna|going to|may|might|about to|thinking (?:of|about)|have to|time to|better)\s+(?:have to\s+)?(?:uninstall|delete|quit|stop playing|find (?:a|another) (?:different )?game)",
 r"\bmay have to delete\b", r"\bi'?m (?:about )?done with this game\b", r"\bi(?:'ll| will) be doing (?:it|the same)", r"looks like i'?ll be doing it again",
 r"\b(?:silece[gğ]im|silerim|silebilirim|bırakaca[gğ]ım|bırakırım|silmeyi düşünüyorum|sileceğim)\b", r"\byoksa sil",
]
def churn(text: str) -> str:
    t = (text or "").lower().replace("\u2019", "'")
    if any(re.search(p, t) for p in DEFINITE): return "definite"
    if any(re.search(p, t) for p in POSSIBLE): return "possible"
    return "none"

import re, sys, os
H = os.path.dirname(os.path.abspath(__file__))
def r(n): return open(os.path.join(H, n), encoding="utf-8").read()
data = r("data.js").replace('if (typeof module !== "undefined") module.exports = DATA;', 'window.JEU1_DATA = DATA;')
eng = r("engine.js"); bots = r("bots.js"); ui = r("ui.js")
js = "\n".join([data, "(function(){" + eng + "})();", "(function(){" + bots + "})();", ui])
html = r("sim.template.html").replace("/*__SCRIPTS__*/", js.replace("</script>", "<\\/script>"))
out = sys.argv[1]; os.makedirs(os.path.dirname(out), exist_ok=True); open(out, "w", encoding="utf-8").write(html); print(out, len(html))

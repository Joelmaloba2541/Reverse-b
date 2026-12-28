import sys, site
print("exe:", sys.executable)
print("version:", sys.version)
print("site-packages:", site.getsitepackages())
import os
sp = site.getsitepackages()[0]
print("fpdf2 dir exists:", os.path.exists(os.path.join(sp, 'fpdf2')))
print("fpdf dir exists:", os.path.exists(os.path.join(sp, 'fpdf')))

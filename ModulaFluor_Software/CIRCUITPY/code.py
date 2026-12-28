# ModulaFluor: MF1 starten. SELECT beim Einschalten gedrueckt halten = Dual-LED-Messung.
import time
from adafruit_pybadger import pybadger

select = pybadger.button.select
time.sleep(0.05)                           # zweite Tastenabfrage abwarten (alle 20 ms)
select = pybadger.button.select or select

if select:
    from dual import app
    app.run()
else:
    from mf import main
    main.run()

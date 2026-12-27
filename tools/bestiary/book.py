"""Verzeichnis aller Figuren."""
import functools
import models_old as old
import models_new as new
import bosses
import models_water as water
import hades_town
import hades_bosses
import hades_crypt
import hades_sewer
import hades_court

MODELS = {
	'dead': lambda: old.revenant(), 'dead_elite': lambda: old.revenant(True),
	'wisp': lambda: old.wisp(), 'wisp_elite': lambda: old.wisp(True),
	'guard': lambda: old.guard(), 'guard_elite': lambda: old.guard(True),
	'nightmare': lambda: old.nightmare(), 'nightmare_elite': lambda: old.nightmare(True),
}
NEW = ['aufhocker', 'nachtkrapp', 'roggenmuhme', 'feuermann', 'wasserspeier', 'kopfloser', 'basilisk', 'lehmgolem', 'weisse_frau', 'bilwis', 'nachzehrer', 'habergeiss', 'pestmaid', 'werwolf']
MODELS.update({n: getattr(new, n) for n in NEW})
WATER = ['ertrunkener', 'unke', 'tatzelwurm', 'nixe', 'wasserross', 'kettenkrebs']
MODELS.update({n: getattr(water, n) for n in WATER})
MODELS.update(bosses.NEW)
MODELS.update(hades_bosses.NEW)
MODELS.update(hades_crypt.NEW)
MODELS.update(hades_sewer.NEW)
MODELS.update(hades_town.NEW)
MODELS.update(hades_court.NEW)
FRAME = {'guard': (105, 165, 75), 'guard_elite': (105, 165, 75), 'nightmare': (80, 150, 40), 'nightmare_elite': (80, 150, 40)}
FRAME.update({n: (100, 150, 60) for n in NEW + WATER})
FRAME.update(bosses.FRAME)
FRAME['dummy'] = (100, 160, 50)


@functools.lru_cache(None)
def build(name):
	return MODELS[name]()

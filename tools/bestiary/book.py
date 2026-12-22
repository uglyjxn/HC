"""Verzeichnis aller Figuren."""
import functools
import models_old as old
import models_new as new
import models_boss as boss
import models_water as water

MODELS = {
	'dead': lambda: old.revenant(), 'dead_elite': lambda: old.revenant(True),
	'wisp': lambda: old.wisp(), 'wisp_elite': lambda: old.wisp(True),
	'guard': lambda: old.guard(), 'guard_elite': lambda: old.guard(True),
	'nightmare': lambda: old.nightmare(), 'nightmare_elite': lambda: old.nightmare(True),
	'dog': lambda: old.dog(), 'count': lambda: old.count(), 'glockengiesser': lambda: boss.glockengiesser(),
}
NEW = ['aufhocker', 'nachtkrapp', 'roggenmuhme', 'feuermann', 'wasserspeier', 'kopfloser', 'basilisk', 'lehmgolem', 'weisse_frau', 'rattenkoenig', 'bilwis', 'nachzehrer', 'habergeiss', 'pestmaid', 'werwolf']
MODELS.update({n: getattr(new, n) for n in NEW})
WATER = ['ertrunkener', 'unke', 'tatzelwurm', 'nixe', 'wasserross', 'kettenkrebs', 'hakenmann', 'wassermann']
MODELS.update({n: getattr(water, n) for n in WATER})
FRAME = {'guard': (105, 165, 75), 'guard_elite': (105, 165, 75), 'nightmare': (80, 150, 40), 'nightmare_elite': (80, 150, 40), 'dog': (110, 150, 65), 'count': (100, 160, 50), 'glockengiesser': (125, 190, 75)}
FRAME.update({n: (100, 150, 60) for n in NEW + WATER})


@functools.lru_cache(None)
def build(name):
	return MODELS[name]()

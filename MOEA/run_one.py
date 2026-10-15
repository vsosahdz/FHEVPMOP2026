"""Run a single P-IMIA experiment. Usage: EXP=01 NGEN=500 python run_one.py"""
import os, time, warnings, numpy as np
warnings.filterwarnings('ignore')
from PMOP_PIMIA import MyPMOP
from PIMIA import IMIA

exp  = os.environ['EXP']
ngen = int(os.environ.get('NGEN', 500))
alg  = 'pimia'

start = time.time()
run = IMIA(exp=exp, pop_size=100, n_gen=ngen, problem=MyPMOP(),
           verbose=False, indicators=['HV','R2','EpsPlus','DeltaP','IGDPlus'])
pop, nds, hv = run()
elapsed = time.time() - start

for lam in range(len(pop)):
    X = [list(np.append(np.array(j), lam/(len(pop)-1))) for j in nds[f'lam{lam}']['X']]
    np.savetxt(f'../MOEARuns/{alg}_nds_lambda{lam}_exp{exp}.txt',
               [list(np.append(X[i], nds[f'lam{lam}']['F'][i])) for i in range(len(X))], delimiter=',')
    Y = [list(np.append(np.array(j), lam/(len(pop)-1))) for j in pop[f'lam{lam}']['X']]
    np.savetxt(f'../MOEARuns/{alg}_pop_lambda{lam}_exp{exp}.txt',
               [list(np.append(Y[i], pop[f'lam{lam}']['F'][i])) for i in range(len(Y))], delimiter=',')
    np.savetxt(f'../MOEARuns/{alg}_hv_lambda{lam}_exp{exp}.txt',
               [[h[0]/10, h[lam+1]] for h in hv], delimiter=',')
np.savetxt(f'../LastOne/PIMIA/exp{exp}.txt', [elapsed])
print(f"exp {exp}: {elapsed:.1f} s")

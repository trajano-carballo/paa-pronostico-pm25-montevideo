# train_modelo_base_pm25.py
"""Línea base PM2.5 — backtesting, modelo final y validación temporal/espacial.
Ejecutar con: submit_cpu train_modelo_base_pm25.py
"""
import os
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import SGDRegressor
from sklearn.pipeline import make_pipeline
from sklearn.compose import TransformedTargetRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

print('Entrenamiento iniciado', flush=True)

# --- Carpeta de resultados propia por ejecución ---
RUN_ID = datetime.now().strftime('%Y%m%d_%H%M%S')
OUTPUT_DIR = Path('/outputs') / 'runs' / RUN_ID
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
print('Carpeta de resultados:', OUTPUT_DIR, flush=True)

SEMILLA = 2026
np.random.seed(SEMILLA)

# --- Carga de datos ---
print('Cargando datos...', flush=True)
URL_PM25 = ('https://raw.githubusercontent.com/trajano-carballo/'
           'paa-pronostico-pm25-montevideo/main/data/processed/'
           'pm25_horario_preprocesado.csv')
df = pd.read_csv(URL_PM25, parse_dates=['timestamp'], index_col='timestamp')

maronas = df[df.estacion.str.contains('Maroñas')].sort_index()
museo   = df[df.estacion.str.contains('Museo')].sort_index()
print(f'Maroñas: {len(maronas)} filas | Museo: {len(museo)} filas', flush=True)

# --- Matrices supervisadas ---
LAGS = [1, 2, 3, 24, 48]
HORIZONTE = 24

def preparar_xy(d, lags=LAGS, horizonte=HORIZONTE):
    d = d.sort_index().asfreq('h')
    s, ev = d['pm25'], d['evaluable'].fillna(False).astype(bool)
    X  = pd.DataFrame({f'lag_{l}': s.shift(l) for l in lags}, index=d.index)
    Y  = pd.DataFrame({f'h{h}': s.shift(-h) for h in range(1, horizonte+1)}, index=d.index)
    EV = pd.DataFrame({f'h{h}': ev.shift(-h) for h in range(1, horizonte+1)},
                      index=d.index).astype('boolean').fillna(False)
    P  = pd.DataFrame({f'h{h}': s.shift(24-h) for h in range(1, horizonte+1)}, index=d.index)
    return X, Y, EV, P

def mask_h(X, Y, EV, P, h, desde=None, hasta=None):
    m = X.notna().all(axis=1) & Y[f'h{h}'].notna() & EV[f'h{h}'] & P[f'h{h}'].notna()
    tz = X.index.tz
    if desde is not None: m &= X.index >= pd.Timestamp(desde, tz=tz)
    if hasta is not None: m &= X.index <= pd.Timestamp(hasta, tz=tz)
    return m

def nuevo_modelo():
    base = make_pipeline(
        StandardScaler(),
        SGDRegressor(loss='squared_error', penalty='l2', max_iter=5000,
                     tol=1e-4, random_state=SEMILLA))
    return TransformedTargetRegressor(regressor=base, transformer=StandardScaler())

def evaluar(y_true, y_pred):
    return {'MAE': mean_absolute_error(y_true, y_pred),
            'RMSE': float(np.sqrt(mean_squared_error(y_true, y_pred))),
            'n': len(y_true)}

def agregar(g):
    return pd.Series({'MAE': np.average(g.MAE, weights=g.n),
                      'RMSE': np.average(g.RMSE, weights=g.n),
                      'n': g.n.sum()})

X_m, Y_m, EV_m, P_m = preparar_xy(maronas)

# --- Backtesting rolling ---
print('Backtesting rolling 2024-2025...', flush=True)
CORTES = [
    ('2024-12-31 23:00', '2025-01-01', '2025-03-31 23:00'),
    ('2025-03-31 23:00', '2025-04-01', '2025-06-30 23:00'),
    ('2025-06-30 23:00', '2025-07-01', '2025-09-30 23:00'),
    ('2025-09-30 23:00', '2025-10-01', '2025-12-31 23:00'),
]

filas = []
for i, (fin_tr, ini_te, fin_te) in enumerate(CORTES, start=1):
    for h in range(1, HORIZONTE + 1):
        m_tr = mask_h(X_m, Y_m, EV_m, P_m, h, '2024-01-01', fin_tr)
        m_te = mask_h(X_m, Y_m, EV_m, P_m, h, ini_te, fin_te)
        if m_tr.sum() < 100 or m_te.sum() == 0:
            continue
        mod = nuevo_modelo().fit(X_m[m_tr], Y_m.loc[m_tr, f'h{h}'])
        y_true = Y_m.loc[m_te, f'h{h}']
        filas.append({'corte': i, 'horizonte': h, 'modelo': 'SGD',
                      **evaluar(y_true, mod.predict(X_m[m_te]))})
        filas.append({'corte': i, 'horizonte': h, 'modelo': 'persistencia',
                      **evaluar(y_true, P_m.loc[m_te, f'h{h}'])})
bt = pd.DataFrame(filas)
print(f'Backtesting: {bt.shape}', flush=True)

global_bt = bt.groupby('modelo')[['MAE','RMSE','n']].apply(agregar).round(3)
por_h = bt.pivot_table(index='horizonte', columns='modelo',
                       values=['MAE', 'RMSE'], aggfunc='mean').round(3)
print(global_bt, flush=True)

# --- Modelo final (2024-2025 completo) y validación 2026 ---
print('Entrenando modelo final...', flush=True)
modelos = {}
for h in range(1, HORIZONTE + 1):
    m_tr = mask_h(X_m, Y_m, EV_m, P_m, h, '2024-01-01', '2025-12-31 23:00')
    modelos[h] = nuevo_modelo().fit(X_m[m_tr], Y_m.loc[m_tr, f'h{h}'])

def validar(d_estacion, etiqueta, desde='2026-01-01', hasta='2026-05-25 23:00'):
    Xv, Yv, EVv, Pv = preparar_xy(d_estacion)
    out = []
    for h in range(1, HORIZONTE + 1):
        m = mask_h(Xv, Yv, EVv, Pv, h, desde, hasta)
        if m.sum() == 0:
            continue
        y_true = Yv.loc[m, f'h{h}']
        out.append({'validacion': etiqueta, 'horizonte': h, 'modelo': 'SGD',
                    **evaluar(y_true, modelos[h].predict(Xv[m]))})
        out.append({'validacion': etiqueta, 'horizonte': h, 'modelo': 'persistencia',
                    **evaluar(y_true, Pv.loc[m, f'h{h}'])})
    return pd.DataFrame(out)

print('Validando en 2026 (temporal y espacial)...', flush=True)
val = pd.concat([validar(maronas, 'temporal (Maroñas)'),
                 validar(museo,   'espacial (Museo Romántico)')])
resumen = val.groupby(['validacion','modelo'])[['MAE','RMSE','n']].apply(agregar).round(3)
print(resumen, flush=True)

# --- Guardado de resultados y metadatos de la corrida ---
bt.to_csv(OUTPUT_DIR / 'backtesting_linea_base.csv', index=False)
por_h.to_csv(OUTPUT_DIR / 'metricas_por_horizonte.csv')
val.to_csv(OUTPUT_DIR / 'validacion_2026_detalle.csv', index=False)
resumen.to_csv(OUTPUT_DIR / 'resultados_linea_base.csv')

SLURM_JOB_ID = os.environ.get('SLURM_JOB_ID', 'no_slurm')
SLURM_JOB_NAME = os.environ.get('SLURM_JOB_NAME', 'no_slurm')
with open(OUTPUT_DIR / 'run_info.txt', 'w') as f:
    f.write(f'run_id={RUN_ID}\n')
    f.write(f'slurm_job_id={SLURM_JOB_ID}\n')
    f.write(f'slurm_job_name={SLURM_JOB_NAME}\n')
    f.write(f'output_dir={OUTPUT_DIR}\n')
    f.write(f'lags={LAGS}\nhorizonte={HORIZONTE}\nsemilla={SEMILLA}\n')

print('Entrenamiento finalizado', flush=True)
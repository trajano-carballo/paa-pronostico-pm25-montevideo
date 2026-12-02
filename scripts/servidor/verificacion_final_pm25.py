# verificacion_final_pm25.py
"""Verificación final PM2.5 — modelo guardado, sin reentrenar (pytest + verificar_resultados.py).
Ejecutar con: submit_cpu verificacion_final_pm25.py   (copiado antes a /app/train/)

Sigue el patrón de train_modelo_base_pm25.py (experiments/servidor/scripts/):
- corre dentro de la imagen tensorflow_ngc_24.04_tf2_py3_mlcv.sif, que trae Python 3.10;
- deja sus resultados en /outputs/runs/<RUN_ID>/ (en JupyterLab: /app/train/outputs/runs/);
- el log del job queda en /app/train/outputs/logs/;
- guarda el código del repo y los paquetes que instala en /outputs/.repo_pm25 y /outputs/.libs_pm25
  (en JupyterLab: /app/train/outputs/.repo_pm25 y .libs_pm25), la misma carpeta donde ya se escriben
  los resultados, para no depender de permisos sobre /work/train (el job 141 falló por eso).

Pasos:
1. Baja el repo del proyecto desde GitHub en un commit fijo (el del tag de entrega, o main).
2. Si faltan, instala xgboost-cpu 3.2.0 (la del dashboard del servidor; xgboost 3.4.1 exige
   Python 3.12), scikit-learn 1.6.1, skforecast 0.24.0, pytest y un pyarrow compatible con
   NumPy 2 (>= 16) en una carpeta propia, sin tocar los paquetes de la imagen. El pyarrow de la
   imagen está compilado con NumPy 1.x y daba el aviso "_ARRAY_API not found" (job 142).
3. Corre pytest con toda la suite (las 12 pruebas originales del prototipo + las agregadas en la
   entrega final) y scripts/verificar_resultados.py con el modelo guardado (no reentrena).
   Guarda las dos salidas en la carpeta del run.
4. Escribe run_info.txt con fecha, usuario, job, log de Slurm, commit, configuración y resultado.
"""
import hashlib
import importlib.metadata as md
import json
import os
import platform
import re
import subprocess
import sys
import tarfile
import urllib.request
from datetime import datetime
from pathlib import Path

print('Verificación iniciada', flush=True)
INICIO = datetime.now().astimezone()

# --- Carpeta de resultados propia por ejecución ---
OUTPUTS = Path(os.environ.get('PM25_OUTPUTS', '/outputs'))
RUN_ID = INICIO.strftime('%Y%m%d_%H%M%S')
OUTPUT_DIR = OUTPUTS / 'runs' / RUN_ID
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
print('Carpeta de resultados:', OUTPUT_DIR, flush=True)

SEMILLA = 42
REPO = 'trajano-carballo/paa-pronostico-pm25-montevideo'
REFS = ['v1.0-entrega-final', 'main']      # se usa el primero que exista
LIBS = OUTPUTS / '.libs_pm25'               # paquetes de este job (no toca la imagen)
CODIGO = OUTPUTS / '.repo_pm25'             # código del repo, por commit
# versión exacta ('3.2.0'), mínima ('>=16') o cualquiera (None)
PAQUETES = {'xgboost-cpu': '3.2.0', 'scikit-learn': '1.6.1', 'skforecast': '0.24.0', 'pytest': None,
            'pyarrow': '>=16'}


def sh256(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def http(url, accept=None):
    req = urllib.request.Request(url, headers={'User-Agent': 'grp01-verificacion-pm25',
                                               **({'Accept': accept} if accept else {})})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


# --- 1. Código del repo en un commit fijo ---
print('Buscando el commit a verificar...', flush=True)
ref, commit = None, None
REPO_LOCAL = os.environ.get('PM25_REPO_LOCAL')   # solo para probar el script fuera del servidor
if REPO_LOCAL:
    ref = 'local:' + subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], cwd=REPO_LOCAL,
                                    capture_output=True, text=True).stdout.strip()
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=REPO_LOCAL, capture_output=True, text=True).stdout.strip()
for r in ([] if commit else REFS):
    try:
        commit = http(f'https://api.github.com/repos/{REPO}/commits/{r}',
                      accept='application/vnd.github.sha').decode().strip()
        ref = r
        break
    except Exception as e:
        print(f'  {r}: no disponible ({e})', flush=True)
if not commit:
    sys.exit('No se pudo obtener el commit del repo desde GitHub')
print(f'Ref: {ref} | commit: {commit}', flush=True)

DIR_REPO = Path(REPO_LOCAL) if REPO_LOCAL else CODIGO / commit
if not (DIR_REPO / 'models' / 'modelo_final.joblib').exists():
    print('Descargando el repo...', flush=True)
    CODIGO.mkdir(parents=True, exist_ok=True)
    tgz = CODIGO / f'{commit}.tar.gz'
    tgz.write_bytes(http(f'https://codeload.github.com/{REPO}/tar.gz/{commit}'))
    destino = CODIGO / f'{commit}_tmp'
    with tarfile.open(tgz) as tar:
        for m in tar.getmembers():
            if m.name.startswith('/') or '..' in Path(m.name).parts or m.issym() or m.islnk():
                sys.exit(f'Entrada no segura en el tar: {m.name}')
        tar.extractall(destino)
    (next(destino.iterdir())).rename(DIR_REPO)
    destino.rmdir()
    tgz.unlink()
print('Repo en:', DIR_REPO, flush=True)

# --- 2. Paquetes (solo si faltan o tienen otra versión) ---
sys.path.insert(0, str(LIBS))


def version(paquete):
    for d in md.distributions(path=[str(LIBS)]):
        if d.metadata['Name'].lower() == paquete.lower():
            return d.version
    return None


def cumple(paquete, requisito):
    instalada = version(paquete)
    if instalada is None:
        return False
    if requisito is None:
        return True
    if requisito.startswith('>='):
        return int(instalada.split('.')[0]) >= int(requisito[2:])
    return instalada == requisito


def especificacion(paquete, requisito):
    if requisito is None:
        return paquete
    return f'{paquete}{requisito}' if requisito.startswith('>=') else f'{paquete}=={requisito}'


faltan = [especificacion(p, v) for p, v in PAQUETES.items() if not cumple(p, v)]
if faltan:
    print('Instalando:', faltan, flush=True)
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', '--upgrade', '--target', str(LIBS), *faltan],
                   check=True)
else:
    print('Paquetes ya instalados en', LIBS, flush=True)

ENV = {**os.environ, 'PYTHONPATH': str(LIBS), 'PYTHONNOUSERSITE': '1', 'PYTHONHASHSEED': str(SEMILLA),
       'PYTHONIOENCODING': 'utf-8'}


def correr(args, archivo):
    print('Ejecutando:', ' '.join(args), flush=True)
    p = subprocess.run([sys.executable, *args], cwd=DIR_REPO, env=ENV, capture_output=True, text=True)
    salida = p.stdout + p.stderr
    (OUTPUT_DIR / archivo).write_text(salida, encoding='utf-8')
    print(salida[-3000:], flush=True)
    lineas = [l for l in salida.strip().splitlines() if l.strip()]
    return p.returncode, lineas


versiones = subprocess.run([sys.executable, '-c',
                            'import sklearn, skforecast, xgboost, pandas, numpy;'
                            'print(sklearn.__version__, skforecast.__version__, xgboost.__version__,'
                            ' pandas.__version__, numpy.__version__)'],
                           env=ENV, capture_output=True, text=True).stdout.strip()
print('sklearn skforecast xgboost pandas numpy:', versiones, flush=True)

# --- 3. Pruebas y verificación de la evaluación final ---
rc_tests, l_tests = correr(['-m', 'pytest', '-v', '-p', 'no:cacheprovider',
                            '--junitxml', str(OUTPUT_DIR / 'junit.xml')], 'pytest.txt')
rc_verif, l_verif = correr(['scripts/verificar_resultados.py', '--salida', str(OUTPUT_DIR)],
                           'verificar_resultados.txt')
# Las 12 pruebas originales del prototipo (las que cita el informe) van dentro de la suite completa.
originales = [l for l in l_tests
              if re.match(r'^tests/test_prototipo\.py::\S+(\[.*\])? (PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)', l)]
originales_ok = sum(1 for l in originales if ' PASSED' in l)
print(f'Pruebas originales del prototipo: {originales_ok} de {len(originales)} pasan', flush=True)

# --- 4. Guardado de metadatos de la corrida ---
freeze = subprocess.run([sys.executable, '-m', 'pip', 'list', '--format=freeze', '--path', str(LIBS)],
                        capture_output=True, text=True).stdout
(OUTPUT_DIR / 'pip_freeze.txt').write_text(freeze, encoding='utf-8')
(OUTPUT_DIR / 'modelo_final.json').write_bytes((DIR_REPO / 'configs' / 'modelo_final.json').read_bytes())

resultado = 'OK' if rc_tests == 0 and rc_verif == 0 and originales_ok == len(originales) == 12 else 'FALLA'
FIN = datetime.now().astimezone()
SLURM_JOB_ID = os.environ.get('SLURM_JOB_ID', 'no_slurm')
SLURM_JOB_NAME = os.environ.get('SLURM_JOB_NAME', 'no_slurm')


def quien_corre():
    """Usuario que corre el job. Dentro del contenedor USER puede estar vacío (job 142): se usa el nombre
    del uid y, si no tiene, el uid; si no hay uid (otro sistema), el grupo."""
    nombre = os.environ.get('USER') or os.environ.get('LOGNAME')
    if nombre:
        return nombre
    if hasattr(os, 'getuid'):
        try:
            import pwd
            return pwd.getpwuid(os.getuid()).pw_name
        except (ImportError, KeyError):
            return f'uid={os.getuid()}'
    return 'grp01'


def log_de_slurm():
    """Ruta del .out del job (la define el --output del .sbatch que genera submit_cpu)."""
    ruta = OUTPUTS / 'logs' / f'{SLURM_JOB_NAME}_{SLURM_JOB_ID}.out'
    return str(ruta) if ruta.exists() else f'{ruta} (no encontrado al terminar)'

with open(OUTPUT_DIR / 'run_info.txt', 'w', encoding='utf-8') as f:
    f.write(f'run_id={RUN_ID}\n')
    f.write('tarea=verificacion final: pytest + scripts/verificar_resultados.py (modelo guardado, sin reentrenar)\n')
    f.write(f'usuario={quien_corre()}\n')
    f.write(f'uid={os.getuid() if hasattr(os, "getuid") else ""}\n')
    f.write(f'grupo=grp01\n')
    f.write(f'nodo={platform.node()}\n')
    f.write(f'slurm_job_id={SLURM_JOB_ID}\n')
    f.write(f'slurm_job_name={SLURM_JOB_NAME}\n')
    f.write(f'slurm_log_file={log_de_slurm()}\n')
    f.write(f'cuda_visible_devices={os.environ.get("CUDA_VISIBLE_DEVICES", "no definida")}\n')
    f.write(f'cpus={os.environ.get("SLURM_CPUS_PER_TASK", "")}\n')
    f.write(f'inicio={INICIO:%Y-%m-%d %H:%M:%S %z}\n')
    f.write(f'fin={FIN:%Y-%m-%d %H:%M:%S %z}\n')
    f.write(f'python={platform.python_version()}\n')
    f.write(f'sklearn_skforecast_xgboost_pandas_numpy={versiones}\n')
    f.write(f'repo=https://github.com/{REPO}\n')
    f.write(f'ref={ref}\n')
    f.write(f'commit={commit}\n')
    f.write(f'configuracion=configs/modelo_final.json sha256={sh256(DIR_REPO / "configs" / "modelo_final.json")}\n')
    f.write(f'modelo=models/modelo_final.joblib sha256={sh256(DIR_REPO / "models" / "modelo_final.joblib")}\n')
    f.write(f'semilla={SEMILLA}\n')
    f.write(f'output_dir={OUTPUT_DIR}\n')
    f.write(f'pytest_exit={rc_tests}\n')
    f.write(f'pytest_resumen={l_tests[-1] if l_tests else ""}\n')
    f.write(f'pytest_originales_prototipo={originales_ok} de {len(originales)} pasan (tests/test_prototipo.py)\n')
    f.write(f'verificacion_exit={rc_verif}\n')
    f.write(f'verificacion_resumen={next((l for l in l_verif if l.startswith("RESULTADO")), "")}\n')
    f.write(f'resultado={resultado}\n')

print((OUTPUT_DIR / 'run_info.txt').read_text(encoding='utf-8'), flush=True)
print('Verificación finalizada:', resultado, flush=True)
sys.exit(0 if resultado == 'OK' else 1)

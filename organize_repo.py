from pathlib import Path
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parent
BACKUP = ROOT.parent / 'clean-snapshot-backup'
GIT = r'C:\Program Files\Git\cmd\git.exe'

def run(*args):
    return subprocess.check_output([GIT, *args], cwd=ROOT, text=True).strip()

def copy(src, dst):
    target = ROOT / dst
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / src, target)

# 00 final submission files
copy('src/messenger.py', 'submission/messenger.py')
copy('Answers.pdf', 'submission/Answers.pdf')
copy('Members.txt', 'submission/Members.txt')

# 01 code snapshots: baseline is the original zip; V1 and V2 are actual local Git snapshots.
with zipfile.ZipFile(r'E:\Downloads\starter-code.zip') as zf:
    original = zf.read('project2/src/messenger.py')
    (ROOT / 'versions/V0-starter').mkdir(parents=True, exist_ok=True)
    (ROOT / 'versions/V0-starter/messenger.py').write_bytes(original)

for ref, dst in [('e459a29', 'V1-certificate'), ('f018c95', 'V2-double-ratchet')]:
    version = run('show', f'{ref}:src/messenger.py')
    path = ROOT / 'versions' / dst / 'messenger.py'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(version, encoding='utf-8')

# V3 is the final implementation (same source as V2; only audit evidence changed).
copy('src/messenger.py', 'versions/V3-security-checks/messenger.py')

# 02 evidence: test output, experiment output, runner/script, and readable chronology.
for filename in ['RND_LOG.md', 'README_SUBMISSION.md', 'final-test-console.txt', 'final-test-output.txt',
                 'final-header-mutations.txt', 'baseline-test.txt', 'v1-certificate-test.txt',
                 'v2-full-tests.txt', 'v2-tamper-output.txt', 'v3-security-experiments.txt',
                 'question6-benchmark.txt', 'win_test_runner.py', 'tamper_experiment.py']:
    src = filename
    if filename == 'baseline-test.txt' and not (ROOT / filename).exists():
        src = str(BACKUP / filename)
    copy(src, f'evidence/{filename}')

# Rebuild zip with exactly the three items requested by the handout.
zip_path = ROOT / 'submission/lab-submission.zip'
if zip_path.exists():
    zip_path.unlink()
with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
    for name in ['messenger.py', 'Answers.pdf', 'Members.txt']:
        zf.write(ROOT / 'submission' / name, arcname=name)

print('folders: submission, versions/V0..V3, evidence')
print('V0/V1/V2/V3 snapshots created; V3 equals final code because V3 was tests only.')
print('submission zip entries:', ', '.join(zipfile.ZipFile(zip_path).namelist()))

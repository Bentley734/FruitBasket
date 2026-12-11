"""Build the FruitBasket phone host with native Windows tools."""

import argparse
from datetime import datetime
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys


def build_stamp(tag, files):
    digest = hashlib.sha1()
    for path in files:
        digest.update(path.read_bytes())
    newest = max(path.stat().st_mtime_ns for path in files) // 1_000_000_000
    return f'{tag}:{digest.hexdigest()[:16]}:{newest}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', required=True, type=Path, help='PS5 Payload SDK directory')
    parser.add_argument('--llvm', required=True, type=Path, help='LLVM-MinGW bin directory')
    parser.add_argument('--nasm', required=True, type=Path, help='path to nasm.exe')
    parser.add_argument('--dev', action='store_true', help='append a timestamp like make DEV=1')
    options = parser.parse_args()
    sdk, llvm, nasm = (path.resolve() for path in (options.sdk, options.llvm, options.nasm))
    versioned = {int(path.stem[6:]): path for path in llvm.glob('clang-*.exe')
                 if path.stem[6:].isdigit()}
    compiler = versioned[max(versioned)] if versioned else llvm / 'clang.exe'
    linker = llvm / 'ld.lld.exe'
    crt = sdk / 'target/lib/crt1.o'
    for path in (compiler, linker, crt, nasm):
        if not path.is_file():
            parser.error(f'file not found: {path}')
    if nasm.name.lower() != 'nasm.exe':
        parser.error('--nasm must point to nasm.exe')

    root = Path(__file__).resolve().parents[2]
    sdk_dir = root / 'sdk'
    runtime = sdk_dir / 'runtime'
    host_build = sdk_dir / 'build'
    store = root / 'apps/fruitbasket'
    store_build = store / 'build'
    environment = dict(os.environ, PYTHONUTF8='1')
    environment['PATH'] = os.pathsep.join((str(nasm.parent), environment['PATH']))

    def run(*args, cwd=root):
        subprocess.run([str(arg) for arg in args], cwd=cwd, env=environment, check=True)

    def build(output, sources, libraries, stamp, *defines):
        objects = []
        for source in sources:
            obj = output.parent / f'{source.stem}.o'
            run(compiler, '--no-default-config', '-target', 'x86_64-sie-ps5', '-isysroot', sdk,
                '-isystem', sdk / 'target/include', '-fno-stack-protector', '-fno-plt', '-femulated-tls',
                '-fvisibility-nodllstorageclass=default', '-O2', '-Wall', '-Wno-unused-function',
                '-I', runtime, '-I', output.parent, f'-DFB_STAMP="{stamp}"', *defines,
                '-c', source, '-o', obj)
            objects.append(obj)
        run(linker, '-m', 'elf_x86_64', '-pie', '-T', sdk / 'ldscripts/elf_x86_64.x',
            '--eh-frame-hdr', '-z', 'max-page-size=0x4000', '-mllvm', '-emulated-tls',
            '--build-id=sha1', '--hash-style=gnu', '-o', output, *objects, crt,
            '-L', sdk / 'target/lib', '-L', sdk / 'target/user/homebrew/lib',
            *libraries, '-lc', '-lSceLibcInternal', '-lSceNet')

    host_build.mkdir(parents=True, exist_ok=True)
    run(sys.executable, 'layout.py', store_build, cwd=store)
    store_inputs = [store / name for name in ('app.c', 'net.c', 'layout.py')]
    store_inputs += sorted(runtime.glob('*.c')) + sorted(runtime.glob('*.h'))
    store_inputs += sorted((sdk_dir / 'layout/phonekit').glob('*.py'))
    store_elf = store_build / 'fruitbasket.elf'
    build(store_elf, [runtime / 'client.c', store / 'app.c', store / 'net.c'],
          ['-lSceSsl', '-lSceHttp', '-lpthread', '-lSceSystemService', '-lSceUserService',
           '-lkernel_web'], build_stamp('FBSTAMP', store_inputs))

    run(sys.executable, '-c',
        'import sys; sys.path.insert(0, "layout"); from phonekit import framework; framework.build(sys.argv[1])',
        host_build, cwd=sdk_dir)
    run(sys.executable, runtime / 'mkcaves.py', host_build)
    run(sys.executable, sdk_dir / 'tools/embed.py', host_build / 'store.h',
        f'STORE_ELF={store_elf}', f'STORE_JSON={store_build / "app.json"}')

    proto = runtime / 'proto.h'
    match = re.search(r'^#define\s+FB_VERSION\s+"([^"]+)"', proto.read_text(encoding='utf-8'), re.M)
    if not match:
        parser.error(f'FB_VERSION not found in {proto}')
    version = match[1]
    if options.dev:
        version += datetime.now().strftime('.%y%m%d%H%M')
    host_inputs = [runtime / name for name in ('host.c', 'edit.c', 'proto.h', 'fbutil.h', 'sha256.h')]
    host_inputs += [host_build / name for name in ('files.h', 'caves.h', 'store.h')]
    output = host_build / 'phoned.elf'
    build(output, [runtime / 'host.c'], ['-lkernel_sys'], build_stamp('PHSTAMP', host_inputs),
          f'-DPHONED_VERSION="{version}"')
    (host_build / 'phoned.version').write_bytes((version + '\n').encode('ascii'))
    print(f'Built {output.relative_to(root)} ({version})')


if __name__ == '__main__':
    main()

"""Exercise the production graph builder with small, deterministic game stubs.

Requires Python 3 and the .NET 8 SDK. No game installation or Unity native
runtime is needed. Production methods are extracted unchanged; stubs supply
only placement/state/room data. This does not validate the model's face sign
or the live game/Harmony lifecycle: see docs/shutter-testing.md.
"""
from pathlib import Path
import subprocess
import re

root = Path(__file__).resolve().parents[1]
out = root / 'tests' / 'obj' / 'shutter-graph'
out.mkdir(parents=True, exist_ok=True)
source = (root / 'scripts' / 'ConductionNetwork.cs').read_text(encoding='utf-8-sig')


def block(signature):
    start = source.index(signature)
    opening = source.index('{', start)
    depth = 1
    i = opening + 1
    # The selected blocks have no braces in string literals. Strip comments
    # for brace counting, while retaining the exact production text in output.
    tokens = re.finditer(r'//[^\n]*|/\*.*?\*/|[{}]', source[opening + 1:], re.S)
    for token in tokens:
        if token.group() == '{':
            depth += 1
        elif token.group() == '}':
            depth -= 1
            if depth == 0:
                return source[start:opening + 1 + token.end()]
    raise ValueError(signature)


signatures = [
    'public class Link', 'public class Node',
    'public Node createNode(Node.Type type)', 'public Node createNode(long roomID)',
    'private int oppositeSideIndex', 'private bool isStructure(', 'private bool isFrame(',
    'private float getEffectiveResistance', 'private struct ShutterSurface',
    'private int wallSideIndex', 'private float surfaceRadiationResistance',
    'public void ThermalResistancesUpdate()', 'private void UpdateNodes(',
]
parts = '\n'.join(block(s) for s in signatures)
program = (root / 'tests' / 'ShutterGraphHarness.cs.txt').read_text()
assert program.count('// PRODUCTION_METHODS') == 1
(out / 'Program.cs').write_text(program.replace('// PRODUCTION_METHODS', parts))
constants = (root / 'scripts' / 'ThermalConstants.cs').as_posix()
(out / 'GraphTests.csproj').write_text(f'''<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net8.0</TargetFramework></PropertyGroup>
  <ItemGroup><Compile Include="{constants}" /></ItemGroup>
</Project>''')
subprocess.run(['dotnet', 'run', '--project', str(out / 'GraphTests.csproj'), '-c', 'Release'], check=True)

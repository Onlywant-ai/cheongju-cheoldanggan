// The same diffuse integrator used in the Yūnagi experiment, now in the survey frame.
import {execFileSync} from 'node:child_process';
import {resolve,join} from 'node:path';
import {readFileSync,writeFileSync,renameSync,existsSync} from 'node:fs';
function invoke(file,args){execFileSync(file,args,{stdio:'inherit'});}
invoke(process.env.PYTHON||'python',['tools/bake_input.py']);
const a=JSON.parse(readFileSync('assets/light.json'));
const header=[...a.grid,a.cell,...a.origin,...a.sun,...a.key,Number(process.argv[2]||1536),a.triangles];
writeFileSync('.work/scene.bin',Buffer.concat([Buffer.from(new Float32Array(header).buffer),readFileSync('.work/reflectors.bin')]));
const win=process.platform==='win32',target=resolve('.work',win?'bounce.exe':'bounce');
const vs=join(process.env['ProgramFiles(x86)']||'','Microsoft Visual Studio/Installer/vswhere.exe');
if(win&&existsSync(vs)){
  const tools=execFileSync(vs,['-latest','-products','*','-requires','Microsoft.VisualStudio.Component.VC.Tools.x86.x64','-property','installationPath'],{encoding:'utf8'}).trim();
  const setup=join(tools,'VC/Auxiliary/Build/vcvars64.bat');
  process.env.PATH=join(vs,'..')+';'+process.env.PATH;
  writeFileSync('.work/compile.cmd',`@echo off\r\ncall "${setup}" > nul\r\ncl /nologo /std:c++17 /EHsc /fp:fast /openmp /O2 /arch:AVX2 /Fo.work/bounce.obj /Fe.work/bounce.exe tools/bounce.cpp\r\n`);
  invoke('cmd.exe',['/d','/c','.work\\compile.cmd']);
}else{
  invoke('g++',['-std=c++14','-O3','-march=native','-fopenmp','tools/bounce.cpp','-o',target]);
}
invoke(target,['.work/scene.bin','.work/new.bin']);
const b=readFileSync('.work/new.bin');
if(b.length!==a.grid[0]*a.grid[1]*a.grid[2]*24)throw Error('Incomplete radiance file.');
renameSync('.work/new.bin','assets/bounce.bin');

invoke(process.execPath,['tools/sunpath.mjs',String(process.argv[2]||1536)])

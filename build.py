# Tankmate build.
#   dist/index.html + dist/models/*.js -> the claude.ai artifact; the tanks load as separate files after the page is up
#   ~/Desktop/chess.html -> one self-contained page (tanks inlined) that opens straight from the Desktop
import base64,os
here=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(here,'index.html')).read()
src=src.replace('<!--OPENINGS-->','<script>'+open(os.path.join(here,'openings.js')).read()+'\n'+open(os.path.join(here,'puzzles.js')).read()+'</script>').replace('<!--QUIZ-->','<script>'+open(os.path.join(here,'quiz.js')).read()+'</script>')
K=('pawn','knight','bishop','rook','queen','king','crater','tree','s_pawn','s_t34','s_kv2','s_kv1','s_king','s_is2','katyusha')
glb={k:base64.b64encode(open(os.path.join(here,'models',k+'.glb'),'rb').read()).decode() for k in K}
os.makedirs(os.path.join(here,'dist','models'),exist_ok=True)
for k in K:open(os.path.join(here,'dist','models',k+'.js'),'w').write(f'(window.TANK_GLB=window.TANK_GLB||{{}}).{k}="{glb[k]}";')
web=src.replace('<!--TANKS-->','<script>window.TANK_SRC='+str([f'models/{k}.js' for k in K])+'</script>')
open(os.path.join(here,'dist','index.html'),'w').write(web)
desk=src.replace('<!--TANKS-->','<script>window.TANK_GLB={'+','.join(f'{k}:"{v}"' for k,v in glb.items())+'}</script>')
open(os.path.expanduser('~/Desktop/chess.html'),'w').write('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<style>[hidden]{display:none!important}</style></head><body>\n'+desk+'\n</body></html>\n')
# docs/ -> GitHub Pages: the web page wrapped in a full document, tanks as separate files
import shutil
os.makedirs(os.path.join(here,'docs','models'),exist_ok=True)
for k in K:shutil.copyfile(os.path.join(here,'dist','models',k+'.js'),os.path.join(here,'docs','models',k+'.js'))
open(os.path.join(here,'docs','index.html'),'w').write('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<style>[hidden]{display:none!important}</style></head><body>\n'+web+'\n</body></html>\n')
open(os.path.join(here,'docs','.nojekyll'),'w').write('')
print('built: page',len(web)//1024,'KB, desktop',len(desk)//1024,'KB')

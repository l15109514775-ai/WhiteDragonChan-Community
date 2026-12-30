"""Blender offline tool. Inspect by default. Render only with --render and --output."""
import argparse, json, sys
from pathlib import Path

def partition(n, spec):
    i, total = map(int, spec.split('/'))
    if not (1 <= i <= total <= n):
        raise ValueError('Expected 1 <= part <= count <= frame count')
    return list(range(1+(i-1)*n//total, 1+i*n//total))

def main():
    import bpy
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--style',choices=['long','bun'],default='long')
    cli.add_argument('--view',choices=['movie','full'],default='movie')
    group=cli.add_mutually_exclusive_group()
    group.add_argument('--part',default='1/1')
    group.add_argument('--frame',type=int)
    cli.add_argument('--render',action='store_true')
    cli.add_argument('--output',type=Path)
    cli.add_argument('--preview',action='store_true')
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    s=bpy.context.scene
    if (s.frame_start,s.frame_end,s.render.fps)!=(1,108,24):
        raise ValueError('Open the 108-frame animation first')
    frames=partition(108,args.part) if args.frame is None else [args.frame]
    if min(frames)<1 or max(frames)>108:raise ValueError('Frame outside 1..108')
    style=s.objects['WDC.Appearance']
    style['Bun']=args.style=='bun'
    style.update_tag()
    bpy.context.view_layer.update()
    cam='Cam09.Wink72.'+('Dress' if args.view=='full' else 'Movie')
    s.camera=s.objects[cam]
    sources=[]
    for obj in s.objects:
        for m in obj.modifiers:
            if m.type=='MESH_CACHE':
                p=Path(bpy.path.abspath(m.filepath)).resolve()
                if not p.is_file() or p.parent!=(Path(bpy.data.filepath).parent/'cache').resolve():
                    raise ValueError('Missing or misplaced cache on '+obj.name)
                sources.append(p)
    if len(set(sources))!=294:raise ValueError('Wrong cache count')
    s.render.use_motion_blur=False
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.resolution_x,s.render.resolution_y=(972,1152) if args.view=='full' else (1080,1350)
    s.render.resolution_percentage=25 if args.preview else 100
    s.cycles.samples=4 if args.preview else (18 if args.view=='full' else 22)
    s.cycles.use_denoising=True
    s.cycles.seed=72
    s.frame_set(frames[0])
    if bool(s.objects['Head.Mouth07'].hide_render)!=(args.style=='bun'):
        raise ValueError('Hair visibility mismatch')
    report=dict(style=args.style,view=args.view,preview=args.preview,frames=[frames[0],frames[-1]],
                count=len(frames),caches=len(sources),render=args.render,completed=0)
    if args.render:
        if not args.output or not args.output.is_absolute():raise ValueError('Provide an absolute --output directory')
        folder=args.output/(args.style+'_'+args.view+('_preview' if args.preview else '_final'))
        folder.mkdir(parents=True,exist_ok=True)
        for f in frames:
            p=folder/('frame_%03d.png'%f)
            if p.exists():raise FileExistsError('Existing frame: '+p.name)
            s.frame_set(f)
            s.render.filepath=str(p)
            if 'FINISHED' not in bpy.ops.render.render(write_still=True) or not p.is_file():raise RuntimeError(str(f))
            report['completed']+=1
    print('WDC_RESULT '+json.dumps(report),flush=True)

if __name__=='__main__':main()

import subprocess, sys, os, time
STREAM = sys.argv[1] if len(sys.argv)>1 else 'rtmp://host.docker.internal:1935/x/<STREAM_KEY>'
OUTDIR = '/tmp/frames'
os.makedirs(OUTDIR, exist_ok=True)
cmd = ['ffmpeg','-hide_banner','-y','-i',STREAM,'-vf','fps=1', os.path.join(OUTDIR,'frame_%06d.jpg')]
print(f"Running: {' '.join(cmd)}")
p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
start=time.time()
while time.time()-start < 12:
    try:
        # Use select or timeout to avoid blocking
        import select
        if select.select([p.stdout], [], [], 0.1)[0]:
            line = p.stdout.readline()
            if not line: break
            print(line.strip())
        else:
            # No data available, check if process is still running
            if p.poll() is not None:
                break
    except:
        # Fallback: just wait a bit and check
        time.sleep(0.1)
        if p.poll() is not None:
            break
p.terminate()
print('done')

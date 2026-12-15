from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"work/qwen4-weight-transfer"));from study import gpu_slot
sys.path.insert(0,str(ROOT/"outputs/Local-image-models"));from generate import generate
name=sys.argv[1];out=ROOT/"outputs/Local-image-models"/"samples";out.mkdir(exist_ok=True)
if name=="photo":
    prompt="A realistic medium-format photograph of two imperfect green pears on a linen cloth beside a half-full clear glass of water on a worn oak kitchen table. Soft late-afternoon light from a window on the left, subtle skin pores on the fruit, optical refraction through the glass, natural shadows, restrained color. No people, no letters, no logo."
else:
    prompt="masterpiece, best quality, amazing quality, newest, anime background illustration, quiet hilltop observatory, silver telescope under a wooden open dome, distant teal mountains, orange cloud at sunset, crisp ink lines, painterly sky, no people, no text"
with gpu_slot("image-"+name):
    generate(name,prompt,out/(name+".png"),617293,1024,1024,None,False)

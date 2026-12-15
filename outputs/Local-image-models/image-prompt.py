from datetime import datetime
import os
from generate import BASE,generate

def main():
    style=input("Enter 1 for a photo, or 2 for a WAI illustration: ").strip()
    if style not in ("1","2"):raise ValueError("Choose 1 or 2")
    model={"1":"photo","2":"wai"}[style];prompt=input("Describe the image: ").strip()
    path=BASE/"generations"/(model+"-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".png")
    generate(model,prompt,path,617293,1024,1024)
    os.startfile(path)

if __name__=="__main__":main()

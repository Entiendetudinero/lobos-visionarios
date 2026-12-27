import torch,sys,time
from diffusers import AutoPipelineForText2Image,AutoPipelineForImage2Image
torch.set_num_threads(4)
t2i=AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo",torch_dtype=torch.bfloat16,variant="fp16",low_cpu_mem_usage=True)
i2i=AutoPipelineForImage2Image.from_pipe(t2i)
sd=int(sys.argv[1])
g=lambda:torch.Generator().manual_seed(sd)
base=t2i(prompt="blurry amateur phone snapshot of a plain white ceramic mug on a messy kitchen table at night, harsh direct flash, dark hard shadows, cluttered background with bottles and dishes, tilted angle, yellow light, grainy low quality",num_inference_steps=4,guidance_scale=0.0,width=640,height=800,generator=g()).images[0]
base.save("q0.png")
adds=["soft studio lighting","neutral background","contact shadow","85mm lens, shallow depth of field background blur","warm catalog color grading"]
for i in range(1,6):
  pr="product photo of a plain white ceramic mug, "+", ".join(adds[:i])
  im=i2i(prompt=pr,image=base,num_inference_steps=8,strength=float(sys.argv[2]),guidance_scale=0.0,generator=g()).images[0]
  im.save(f"q{i}.png");print(i,pr,flush=True)

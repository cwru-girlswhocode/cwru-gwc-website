import pathlib
from PIL import Image, ImageOps

#Maximum edge length for the optimized images
MAX_EDGE = 1400

#Defines the path to the pictures directory
#The path is constructed relative to the location of this script file
PICTURES = pathlib.Path(__file__).resolve().parent.parent / 'src' / 'pictures'

#Initialize a list to hold the images and their dimensions
image_rows = []

for p in PICTURES.rglob('*'): 
    #Don't open every file, only images! else --> error: cannot identify image file
    if p.suffix.lower() not in {'.jpg', '.jpeg', '.png', '.bmp'}: 
        continue # Skip non-image files

    #Get the size of the image file
    size_before = p.stat().st_size

    with Image.open(p) as opened:
        #Correct orientation based on EXIF data
        im = ImageOps.exif_transpose(opened)
        #Get the original width and height of the image
        w, h = im.size     

        #Get the max of the two dimensions and compare it to 1.0 to see if resizing is needed
        scale = min(1.0, MAX_EDGE / max(w, h)) 
        new_w, new_h = round(w * scale), round(h * scale)

        if scale < 1.0:
            #Resize the image if it exceeds the maximum edge length
            im = im.resize((new_w, new_h), Image.LANCZOS)
            im.save(p, optimize=True, quality=85)  #Save the optimized image
    
    #Get the size of the optimized image file
    size_after = p.stat().st_size

    #Append the image information to the list for later reporting
    #Show size before and after optimization, the image name, original dimensions, new dimensions, and scale factor
    image_rows.append((size_before, size_after, p.name, w, h, new_w, new_h, scale))

#Sorts images by size in descending order (by size because it is the first element of the tuple)
image_rows.sort(reverse=True)

#Prints the optimization results for each image, showing the original and new dimensions, as well as the size reduction
for size_before, size_after, name, w, h, nw, nh, scale in image_rows:
    if scale < 1.0:
        print(f"{name:<26} {w}x{h} -> {nw}x{nh}"
              f"   {size_before/1048576:5.2f} MB -> {size_after/1024:6.0f} KB")
    else:
        print(f"{name:<26} {w}x{h}   already under {MAX_EDGE}px, skipped")

#Calculate the total size before and after optimization, and count how many images were resized
total_before = sum(row[0] for row in image_rows)
total_after = sum(row[1] for row in image_rows)
resized = sum(1 for row in image_rows if row[7] < 1.0)

#Print a summary of the optimization results
print(f"{resized} resized, {len(image_rows) - resized} already fine")
print(f"{total_before/1048576:.2f} MB -> {total_after/1048576:.2f} MB")
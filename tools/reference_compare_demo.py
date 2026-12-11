import cv2, numpy as np, time, sys
src, outdir = sys.argv[1], sys.argv[2]
ref = cv2.imread(src)
h, w = ref.shape[:2]
# --- make a "bad part" by digitally removing features ---
test = ref.copy()
mask = np.zeros((h, w), np.uint8)
cv2.circle(mask, (655, 545), 58, 255, -1)          # weld nut removed
cv2.circle(mask, (697, 697), 22, 255, -1)          # one spot/stud removed
cv2.ellipse(mask, (675, 1222), (52, 38), 0, 0, 360, 255, -1)  # one projection weld removed
test = cv2.inpaint(test, mask, 9, cv2.INPAINT_TELEA)
# simulate re-loading the part: small shift/rotation + lighting change + noise
M = cv2.getRotationMatrix2D((w/2, h/2), 1.2, 1.0); M[:, 2] += (14, -9)
test = cv2.warpAffine(test, M, (w, h), borderMode=cv2.BORDER_REFLECT)
test = cv2.convertScaleAbs(test, alpha=0.9, beta=12)
test = np.clip(test + np.random.normal(0, 4, test.shape), 0, 255).astype(np.uint8)
cv2.imwrite(f"{outdir}/test_bad_part.jpg", test)

t0 = time.perf_counter()
g1 = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY); g2 = cv2.cvtColor(test, cv2.COLOR_BGR2GRAY)
# 1) align test to reference (ORB features + homography)
orb = cv2.ORB_create(3000)
k1, d1 = orb.detectAndCompute(g1, None); k2, d2 = orb.detectAndCompute(g2, None)
m = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d2, d1), key=lambda x: x.distance)[:500]
H, _ = cv2.findHomography(np.float32([k2[x.queryIdx].pt for x in m]), np.float32([k1[x.trainIdx].pt for x in m]), cv2.RANSAC, 3)
al = cv2.warpPerspective(g2, H, (w, h))
t1 = time.perf_counter()
# 2) normalise lighting, then difference -> heat map
def norm(g): 
    g = cv2.GaussianBlur(g, (7, 7), 0)
    return cv2.createCLAHE(2.0, (8, 8)).apply(g)
diff = cv2.absdiff(norm(g1), norm(al))
diff = cv2.morphologyEx(diff, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
valid = cv2.warpPerspective(np.full_like(g2, 255), H, (w, h)); valid = cv2.erode(valid, np.ones((25,25),np.uint8))
diff[valid == 0] = 0
heat = cv2.applyColorMap(cv2.normalize(diff, None, 0, 255, cv2.NORM_MINMAX), cv2.COLORMAP_JET)
# 3) threshold -> black/white defect mask -> boxes
_, bw = cv2.threshold(diff, 40, 255, cv2.THRESH_BINARY)
bw = cv2.dilate(bw, np.ones((9, 9), np.uint8))
cnts, _ = cv2.findContours(bw, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
boxes = [cv2.boundingRect(c) for c in cnts if cv2.contourArea(c) > 400]
t2 = time.perf_counter()
print(f"align {1000*(t1-t0):.0f} ms, diff+detect {1000*(t2-t1):.0f} ms, total {1000*(t2-t0):.0f} ms, regions={len(boxes)}")
for b in boxes: print("  region", b)
res = cv2.cvtColor(al, cv2.COLOR_GRAY2BGR)
for x, y, bw_, bh in boxes: cv2.rectangle(res, (x, y), (x+bw_, y+bh), (0, 0, 255), 6)
overlay = cv2.addWeighted(cv2.cvtColor(g1, cv2.COLOR_GRAY2BGR), 0.5, heat, 0.5, 0)
# glare demo: plain Otsu black/white of the good part
_, otsu = cv2.threshold(cv2.GaussianBlur(g1,(5,5),0), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
def lab(im, t):
    im = im if im.ndim == 3 else cv2.cvtColor(im, cv2.COLOR_GRAY2BGR); im = im.copy()
    cv2.rectangle(im, (0, 0), (w, 70), (255, 255, 255), -1); cv2.putText(im, t, (15, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 3); return im
panel = np.hstack([lab(ref, "1 Reference (good)"), lab(test, "2 New part (3 defects)"), lab(overlay, "3 Difference heat map"), lab(res, "4 Result: NOT OK")])
cv2.imwrite(f"{outdir}/demo_panel.jpg", cv2.resize(panel, None, fx=0.5, fy=0.5), [cv2.IMWRITE_JPEG_QUALITY, 85])
cv2.imwrite(f"{outdir}/otsu_bw.jpg", cv2.resize(np.hstack([lab(ref,"Colour"), lab(otsu,"Plain black/white")]), None, fx=0.5, fy=0.5))

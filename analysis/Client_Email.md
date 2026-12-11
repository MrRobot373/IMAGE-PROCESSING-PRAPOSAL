Subject: Part Inspection System (Jetson Orin) – Clarifications and Proposed Camera Setup

Dear Sir,

Thank you for sharing the part details and images. We have studied the CAD views and the photos of the part on the fixture. Below is our proposed setup and a few points we need to confirm before we finalise the proposal.

**Proposed setup**
- An overhead rod/frame across the robot bay, above the fixture, holding **2 industrial cameras** (each covering about half of the 1060 mm part) and **LED lights**.
- The fixed position and controlled lighting give consistent, reliable images, which the 2–3 mm position check needs.
- Images are captured **after welding is complete and the robot has moved to its home position**, so the cameras stay out of the robot's path.
- Cameras will have a protective cover against spatter and fumes.
- Processing is done on the **Jetson Orin**, with OK/NG shown on a screen.

**From the photos, our understanding of the welds**
- MIG weld: 2 short beads at each end joint (end bracket to main beam), i.e. about 4 beads per part.
- Spot/projection welds: about 6 on each centre nut bracket, plus welds on the two end plates.
- Please confirm or correct this count for each variant.

**Points to confirm**
1. **Camera mounting:** Is there space above the fixture to mount the rod with cameras and lights without interfering with the robot? A photo or layout of the robot bay with approximate dimensions would help.
2. **Inspection position:** Can we inspect the part on the same fixture after welding? In the photos, the components appear to be on the face that points down on the fixture. Please confirm which face of the part faces up during clamping.
3. **Variants:** We received CAD views of 3 variants. Please share the 4th, and list which components each variant has.
4. **Weld details:** Please mark all spot weld and MIG weld locations on a drawing or photo for each variant.
5. **"Wrong component":** What kind of wrong component can occur in practice (e.g. different nut size, LH/RH bracket)?
6. **Same part or different parts:** Will this station run only these 4 variants of the same part, or may other parts or materials (different shape, size or surface finish) come to this fixture in the future?
7. **Reference photos:** Please share photos of each variant from 3 angles: top view, and at about 45° from each end, covering the MIG weld joints. This tells us whether 2 top cameras are enough or angled cameras are needed at the weld joints.
8. **Sample parts:** For training and testing on site, can you provide about 50 good parts per variant and a few deliberately defective parts (missing component, missing weld, shifted component)?
9. **Cycle time:** What is the available cycle time per part?
10. **Result output:** Should the system only show OK/NG on screen, or also send a signal to the PLC (e.g. stop or reject)? If PLC, please share the PLC make and model.
11. **Hardware scope:** Please confirm the Jetson Orin model (Nano / NX / AGX). Will cameras, lights and the mounting frame be supplied by us or by your side?

Once we receive this information, we will share a 2-page proposal with scope, assumptions and timeline.

Thanks and regards,
[Your Name]
[Designation], GMS
[Phone]

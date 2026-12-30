% AeroScan Structure Inspection Drone
% System Description (fictional demo document)

| Item | Value
| Document number | AS-SD-021
| Revision | A
| Prepared by | Flight Systems Engineering
| Status | Demo data, not a real product

[[pagebreak]]

# 1. Introduction

AeroScan is an unmanned aircraft that inspects bridges, towers and tall buildings. It flies close to the structure, takes detailed pictures and looks for cracks, rust and loose parts. The drone replaces work that would otherwise be done by people on ropes or lifting platforms.

This document describes the drone, its ground station and the way in which an inspection is planned and carried out. It is written for inspection managers, pilots and maintenance staff. Legal requirements for flying differ between countries and are not covered here.

The drone stays in the air for up to 42 minutes with a full battery.

The system was developed together with companies that own bridges and power lines. Their main request was to receive a clear list of defects and not thousands of pictures. For this reason, the software that analyses the pictures is as important as the aircraft itself.

## 1.1 Intended Use

The drone is intended for the visual inspection of outdoor structures in daylight. It is not intended for the delivery of goods or for flying above crowds. A trained pilot must be present during every flight, even when the drone follows an automatic route.

- Periodic inspection of bridges and dams
- Inspection of towers and power lines
- Assessment of damage after a storm
- Documentation of construction work

[[textbox]] NOTE: The drone must not be flown when the wind is stronger than 12 metres per second.

# 2. System Overview

The system consists of the aircraft, a ground station, a set of batteries and a transport case. The aircraft has six motors and can land safely if one of them fails. The camera is mounted at the front, so that it can look directly at a wall or upwards at the bottom of a bridge.

The ground station is a tablet with two control sticks. It displays the view from the camera, the position of the drone and the progress of the inspection. A second screen can be connected for a structural engineer who wants to follow the flight.

All parts fit into one case that a single person can carry. The case protects the equipment from rain and dust, and includes a charger that works from a vehicle or from the mains.

## 2.1 Main Assemblies

| Assembly | Function | Location
| Airframe | Carries all other parts | Aircraft
| Camera unit | Takes pictures of the structure | Front of aircraft
| Distance sensors | Prevent contact with the structure | All sides of aircraft
| Flight computer | Controls the flight | Centre of aircraft
| Tablet | Displays and controls the inspection | Ground station

## 2.2 Obstacle Avoidance

Sensors on every side of the aircraft measure the distance to nearby objects. When the drone comes too close to an object, it slows down and then stops. The pilot can move it away from the object, but cannot force it to move closer.

[[textbox]] The sensors detect a cable as thin as 8 mm from a distance of 15 metres.

Near large steel structures the compass is not reliable. In such places the drone uses its cameras and distance sensors to hold its position. The pilot is informed when this happens, and no action is required.

## 2.3 Picture Analysis

Every picture is stored together with the position from which it was taken. After the flight the software compares the pictures with those from previous inspections and marks the differences. An engineer reviews each marked area and decides whether it is a defect.

During the first year of use the software found nine out of ten cracks that were later confirmed by an engineer. Areas that are hidden by plants or by dirt are marked as not inspected, so that they can be visited again.

# 3. Performance

This chapter describes the behaviour of the drone in calm and dry weather. Wind, cold and rain shorten the flight. The ground station calculates the remaining flight time continuously and takes the present conditions into account.

| Mode | Parameter | Value
| Inspection | Flight speed | 2 m/s
| Inspection | Smallest visible crack | 0.2 mm
| Transit | Flight speed | 16 m/s
| Transit | Control range | 7 km

The quality of the pictures depends mainly on the light. In dark places, such as the inside of a box girder, the drone uses its own lamps. The pilot can adjust the lamps from the ground station if the surface reflects too much light.

[[textbox]] IMPORTANT: In freezing weather the flight time is reduced by 35 percent.

The drone holds its position with great precision, even when the wind changes direction. Small movements are corrected by the camera mount, so that the pictures remain sharp. When the wind becomes too strong for clear pictures, the inspection is paused.

# 4. Operation

An inspection begins with a plan. The pilot marks the structure on a map, and the software suggests a route that covers every surface. The route can be stored and used again, which makes it easy to compare inspections from different years.

## 4.1 Before the Flight

The pilot follows the same process before every flight. The process is shown in the chart below, and the ground station does not allow a take-off until it has been completed.

[[flowchart]] Inspect the propellers | Switch on and run the self-test | Battery above 60 %? | Take off and climb to 20 m | Charge for 45 minutes

The area below the flight must be closed to people. A helper on the ground watches the area and warns the pilot if somebody enters it. The pilot and the helper communicate by radio.

## 4.2 During the Flight

+ Fly to the starting point and confirm that the pictures are sharp.
+ Start the automatic route.
+ Watch the camera view and the distance to the structure.
+ Pause the route if a person or a vehicle enters the area.
+ Return to the landing point when the ground station asks for it.

The pilot can stop the route at any time and take additional pictures. When the pilot releases the control sticks, the drone stops and holds its position. The route continues from the same place after the pilot confirms it.

If the connection is lost, the drone completes the present section of the route and then returns to the landing point. It keeps a safe height during the return. The pilot can take control again as soon as the connection is restored.

## 4.3 After the Flight

The pictures are copied to the tablet, and the software checks that none of them is missing. The pilot writes a short summary of the flight and records any unusual event. The batteries are left to cool before they are charged again.

# 5. Maintenance

The pilot performs a short check after every flight, and a technician performs a full service at fixed intervals. The drone counts its flight hours and reports when a service is due. A drone with an overdue service cannot take off.

| Task | Interval | Performed by
| Clean camera and sensors | After each flight | Pilot
| Inspect propellers | Before each flight | Pilot
| Replace propellers | Every six months | Technician
| Full service | Yearly | Technician

Each motor is designed for one thousand five hundred hours of flight and is replaced as a complete unit. Repairs to the airframe must be performed by the manufacturer, because hidden damage can cause a failure in the air.

Batteries are stored in a cool and dry place. A battery that is swollen, wet or damaged must not be charged. Old batteries are returned to the supplier and must not be placed with ordinary waste.

# 6. Safety

The propellers can cause serious injury. Nobody may approach the drone until all the motors have stopped. The pilot must remove the battery before touching the propellers or the camera.

The pilot must be able to see the drone during the whole flight. Flights near an airport require a special permit. The pilot must land immediately when a rescue helicopter or another aircraft approaches the area.

Pictures may show people or private property. They are used only for the inspection and are deleted when they are no longer required. Access to the pictures is limited to the inspection team.

# 7. Glossary

- Route: the path that the drone follows during an inspection
- Ground station: the tablet and the controls that are used by the pilot
- Box girder: a hollow beam that supports a bridge
- Transit: the flight between the landing point and the structure

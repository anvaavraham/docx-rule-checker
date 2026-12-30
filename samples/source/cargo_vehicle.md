% MuleTrack Autonomous Cargo Vehicle
% System Description (fictional demo document)

| Item | Value
| Document number | MT-SD-014
| Revision | B
| Prepared by | Vehicle Engineering
| Status | Demo data, not a real product

[[pagebreak]]

# 1. Introduction

MuleTrack is an unmanned ground vehicle that carries supplies over rough terrain. It follows a planned route, avoids obstacles and stops when it cannot continue safely. The vehicle reduces the need for people to carry heavy loads, and it allows supplies to be delivered when a road is closed to normal traffic.

This document describes the vehicle, its control station and its supporting equipment. It explains what the vehicle does, how it is prepared for a journey and how it is kept in good condition. It does not replace the operator manual or the maintenance manual.

{runs} The vehicle carries a payload of up to 6|00 kg| on level ground.

The vehicle was designed around commercially available parts wherever possible. This decision simplifies the supply of spare parts and allows many repairs to be made in an ordinary workshop. Parts that are unique to the vehicle are marked in the parts list.

## 1.1 Intended Use

The vehicle is intended for the transport of goods in areas where a driver would be exposed to difficult conditions. It is not designed to carry passengers. It must not be used on a public road without an escort and the approval of the local authority.

- Delivery of food, water and medical supplies
- Transport of tools and building materials
- Evacuation of damaged equipment
- Support of rescue teams after a natural disaster

# 2. System Overview

The system includes the vehicle, a portable control station and a charging trailer. One control station can supervise several vehicles. The charging trailer carries spare batteries, a small crane and a basic set of tools.

The body of the vehicle is a welded steel frame with a flat cargo deck. Rails along both sides of the deck accept standard straps and containers. The drive motors are placed inside the wheels, which leaves the centre of the frame free for the batteries and the electronics.

{footnote} The batteries are protected by a sealed housing and can be replaced in the field.|A full battery set stores 48 kWh of usable energy.

## 2.1 Main Assemblies

| Assembly | Function | Location
| Frame and deck | Carries the load | Centre
| Wheel motors | Drive and braking | Wheels
| Sensor mast | Observes the route | Front
| Navigation computer | Plans and controls movement | Under the deck
| Battery set | Supplies energy | Under the deck

## 2.2 Navigation

The navigation computer combines satellite positioning, wheel sensors and images from the cameras. If satellite positioning is lost, the vehicle continues with the remaining sources and lowers its speed. The control station informs the operator that the position is less certain than usual.

A map of the area is loaded before the journey. The operator marks a destination and any areas that must be avoided. The computer suggests a route, and the operator approves it or requests a different one. During the journey the vehicle updates the map with the obstacles that it encounters.

{hardwrap} With a full battery set and a normal load the vehicle can travel a distance of|one hundred and twenty kilometres before it has to be recharged.

The vehicle recognises people, vehicles, fences and holes. It keeps a safe distance from people at all times. When a person stands in the route, the vehicle stops, sounds a short tone and waits. It continues only after the route is clear.

{textbox} CAUTION: The vehicle needs 9 metres to stop from full speed on a wet surface.

# 3. Performance

The figures in this chapter were measured with a new vehicle on a prepared test track. Soft sand, deep mud and steep slopes reduce the performance. The route planner takes these conditions into account when it estimates the time of arrival.

| Surface | Parameter | Value
| Paved road | Top speed | 40 km/h
| ^ | Energy use | 0.35 kWh/km
| Soft sand | Top speed | 12 km/h
| ^ | Energy use | 0.90 kWh/km

{tracked} The vehicle can climb a slope of |25 degrees|31 degrees| with a full load.

Cold weather reduces the energy that is available from the batteries. The battery housing includes a heater that is switched on before the journey begins. In hot weather the cooling fans run even when the vehicle is parked, and this is not a sign of a fault.

{break} Water crossing depth:|no more than 0.7 m at walking speed.

The vehicle is stable with an evenly distributed load. A tall or uneven load raises the centre of gravity, and may cause the vehicle to refuse a route that crosses a side slope. The control station displays the estimated stability before the journey begins.

# 4. Operation

A single trained operator can supervise a journey. The operator does not steer the vehicle in normal conditions, but can take control at any time by using the hand controller. Manual control always takes priority over the navigation computer.

## 4.1 Preparing a Journey

+ Inspect the wheels, the frame and the sensor mast for visible damage.
+ Secure the load with straps and close the side rails.
+ Connect the control station and confirm the battery level.
+ Select the destination and review the suggested route.
+ Move all people away from the vehicle and approve the start.

{runs} The radio link works up to approx. |8.5| km from the control station, e.g. in open terrain with no hills.

## 4.2 During the Journey

The control station displays the position of the vehicle, the view from the front camera and a list of recent events. The operator can pause the journey, change the destination or order the vehicle to return. Each instruction is confirmed by the vehicle before it is carried out.

If communication is lost, the vehicle continues to the next safe waiting point and stops there. It tries to restore the link at regular intervals. When the link cannot be restored, the vehicle returns along the route that it has already travelled, because this route is known to be passable.

{pagebreak} A convoy of vehicles that follows a single leader can deliver a total load of|5 tonnes in one night without any driver in the area.

## 4.3 After the Journey

The load is removed before the vehicle is charged. The operator checks the wheels for trapped stones and wire, and cleans the camera windows. The journey record is copied to the control station, where it can be used to improve the map for the next journey.

# 5. Maintenance

Regular maintenance prevents most failures. The vehicle counts its working hours and informs the operator when a task is due. A task can be postponed once, but the vehicle will not begin a new journey if a safety-related task is overdue.

| Task | Interval | Performed by
| Clean camera windows | After each journey | Operator
| Check wheel bolts | Weekly | Operator
| Inspect frame welds | Every six months | Technician
| Replace brake pads | Yearly | Technician

{link} Software updates are published on the |support website|, together with a list of the changes in each version.

{nested} Wheel motor replacement unit|Peak torque|1,100 Nm|Unit weight|38 kg

Damaged batteries must be stored outdoors in the metal box that is supplied with the charging trailer. They must be returned to the supplier and must not be placed with ordinary waste. A battery that has been dropped is considered damaged even when no mark is visible.

# 6. Safety

A red emergency button is located on each corner of the vehicle. Pressing any button disconnects the motors and applies the brakes. The vehicle can be started again only after the button has been released and the operator has confirmed that the area is clear.

People must not ride on the cargo deck. Nobody should stand between the vehicle and a wall, because the vehicle may adjust its position before it moves away. Loose clothing should be kept away from the wheels during manual control.

The vehicle emits a soft sound while it is moving, so that people nearby can hear it. The sound must not be disabled in areas where people are present. At night, the marker lights are switched on automatically.

# 7. Glossary

- Payload: the goods that are carried on the deck
- Route planner: the software that selects the path of the vehicle
- Waiting point: a place where the vehicle can stop safely
- Convoy: a group of vehicles that travel together

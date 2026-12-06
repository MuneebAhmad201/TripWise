# TripWise - Lahore Commute Companion (Tkinter Prototype)

Desktop prototype of the TripWise app (Applied HCI semester project) built with Python and Tkinter.
It lets a commuter compare **City Bus B-17**, **Orange Line Metro M1** and **Careem** for a
Johar Town -> FAST-NUCES trip, track a trip, read alerts, report issues, view analytics and manage settings.

**Team:** Muhammad Muneeb Ahmad (24F-0557) - Zain (24F-0756) - Talha Chaudhry (24F-0725)

> **Prototype notice:** routes, fares, ML confidence, alerts, live tracking and analytics are
> *illustrative sample data*. No GPS, bus feed, trained ML model, real login or payment is connected.
> Data you save stays in `storage/user_data.json` on your own computer.

## Features (18 screens)
Welcome/Sign-in - Create account - Preferences - Home - Route planner (filter/sort) - Fare compare overview and detail -
Live tracking (canvas) - Smart alerts - Report issue - Lifetime tracker - Analytics (canvas charts) -
Scenario planning - Accessibility (high contrast / large text) - Profile - Edit profile - About/Feedback - Privacy & data.

## Run
```bash
# Windows
py -3 main.py
# macOS / Linux  (Ubuntu: sudo apt install python3-tk)
python3 main.py
```
Requires Python 3.8+ with Tkinter (included in the standard Windows/macOS installers). No pip packages needed.

## Project structure
```
TripWise/
  main.py            # whole app: mock data, storage, themes, 18 screens
  storage/           # user_data.json is created here at runtime (git-ignored)
  requirements.txt
  README.md
  .gitignore
```

## Demo flows
1. **Plan and compare:** Sign In -> Search -> Search -> Compare fares -> Select Metro -> Select this route
2. **Track and report:** Tracker -> Report an issue -> choose Bus Delay -> Submit
3. **Personal review:** Tracker -> Lifetime -> Analytics -> Profile -> Accessibility -> Save

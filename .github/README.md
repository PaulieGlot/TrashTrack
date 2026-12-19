# Welcome to TrashTrack - A Centralized Database of Crowdsourced Litter Pickup Data

## Garbage stinks.
Both literally and figuratively. Improperly disposed waste is an increasingly prevalent issue in societies around the world, causing incalculable damage to man-made and natural environments, and indeed taking human lives through the spread of disease.

TrashTrack provides environmentally-minded citizen scientists with an opportunity to help collect data about global garbage accumulation patterns while making an active and visible impact in their local communities.

We hope, through our efforts and yours, to help identify and address the causes of improper waste disposal, and assist municipal administrations in eliminating pain points of their waste management systems.

## Table of Contents
- [Navigating the App](#navigating-the-app)
- [Accessing Your Account](#accessing-your-account)
- [Recording a Walk](#recording-a-walk)
- [Seeing Your Impact](#seeing-your-impact)
- [Logging Out](#logging-out)
- [TrashTrack for Geographers](#trashtrack-for-geographers)
  - [Downloading the High-Level Report](#downloading-the-high-level-report)
  - [Desktop - QGIS Quick Start](#desktop---qgis-quick-start)
  - [Mobile - Using QField](#mobile---using-qfield)

# Navigating the App

The navbar at the bottom of the screen provides the majority of navigation functionality. From left to right:

1. User Account Screen
2. Low-Level Report / "Legacy" Screen
3. Main Tracking Screen
4. High-Level Report Download Screen
5. Exit Application

The User Account screen provides utilities for login and account creation. The Low-Level Report screen, also called the Legacy screen, shows a graph of the user's walks. The Main Tracking screen provides the core walk-tracking functionality.

# Accessing Your Account

If you have already created an account, you can log in directly on the User Account screen by entering your username and password and selecting `Log In` below.

If you do not yet have an account, click the `Create Account` button to enter the Account Creation screen. Enter your desired username and password and press `Submit`. You will not automatically be signed in by creating an account; you will need to return to the Login screen.

# Recording a Walk

Press the `Start Tracking!` button on the Main Tracking screen to begin tracking the walk. While your walk is being tracked, your device will poll the location engine for your geographic coordinates every 30 seconds. Each coordinate pair returned by the engine will be added as a point on the walk.

Press this button again to finish the walk. You will be presented with a popup prompting you for the weight of garbage collected over the whole walk. Enter this weight in ounces into the text field and press `Submit`. Your best guess of the weight is fine, but data from a calibrated scale is much more useful if you can provide it.

The walk record will be uploaded to your account, and its data will now appear in your Legacy screen and in the high-level GeoJSON data.

# Seeing Your Impact

The Low-Level Report screen—also referred to as the Legacy screen—gives you a personal overview of your cleanup efforts. Accessible from the second icon on the bottom navigation bar, this screen displays a visual graph of your recorded walks, allowing you to track your individual progress and total garbage collected over time.

To explore broader, community-wide trends or map your routes in detail, switch to the High-Level Report Download screen to export the complete dataset as a `.geojson` file.

# Logging Out

The `Log Out` button is found on the User Account screen. Logging out will delete your session token and remove your access to walk tracking and Low-Level Report functionality. You can still access the High-Level Report while not logged in.

# TrashTrack for Geographers

TrashTrack's high-level reports are generated in GeoJSON format for maximum compatibility with industry-standard GIS software. If you already have a preferred GIS suite, it should work just fine.

If you are new to working with geospatial data—welcome aboard! We are quite proud to be your introduction to this incredible area of data science.

The process of visualizing and interpreting the high-level data will happen in a GIS suite. This is a piece of software for rendering geospatial data overlaid onto maps in various ways. Locally-executed and browser-based options exist for this purpose, for both desktop and mobile platforms.

To keep everything useful, free, and accessible, this tutorial will ignore browser-based solutions in favor of locally-run free and open-source software, all of which is available at zero cost.

### Downloading the High-Level Report

Download the high-level report file from the TrashTrack application by opening the High-Level Report Download screen and clicking or tapping the `Download GeoJSON` button. The report will be downloaded as `trashtrack.geojson` and will be saved in your `Downloads` folder.

### Desktop - QGIS Quick Start

Download and install QGIS from their official download page at https://qgis.org, then open the application.

Use `Ctrl+Shift+V` and select the `trashtrack.geojson` file to load it as a data layer. Alternatively, drag and drop the `trashtrack.geojson` file into the `Layers` pane from your file browser.

You should now see the scattered data points on a blank screen. In order to overlay this onto a real map, we will use the QuickMapServices plugin.

First, install the plugin. Navigate to `Plugins > Manage and Install Plugins...` and search for QuickMapServices in the search bar. Click `Install Plugin` and then close the menu.

Next, load a map layer from QMS. Navigate to `Web > QuickMapServices` and select your preferred map from the list. The data points should now be plotted atop your selected map layer.

>_Note: In QGIS, a fresh install of QuickMapServices sometimes only shows a few basic maps. If this is the case for you, navigate to `Web > QuickMapServices > Settings > More services > Get contributed pack` to install the rest._

Currently, only unweighted point coordinates are plotted—additional display formats can be created by right-clicking the data layer in the `Layers` pane and selecting the `Properties` menu, then modifying the options in the `Symbology` tab.

### Mobile - Using QField

Download and install QField for QGIS from the Google Play Store or the Apple App Store, then open the application.

Ensure your `trashtrack.geojson` file is saved locally on your device, such as in your `Downloads` folder. Tap `Open local file` on the home screen and navigate to the `trashtrack.geojson` file, then select it to load the dataset.

You should now see the scattered data points on a blank screen. In order to overlay this onto a real map, we will enable one of QField's built-in basemaps. Tap the menu icon in the top-left corner to open the side panel, then tap the gear icon to open the `Settings` menu. Under the `General` tab, scroll down and toggle on a basemap option such as OpenStreetMap.

Return to the map view and your data points should now be plotted atop the street map. While mobile styling options are more limited than on desktop, you can still inspect individual data points by tapping directly on them to view their underlying report data.

 
//
// The Coastline Evolution Model 2D (CEM2D) - © Copyright 2019 Chloe Leach 
// 
// The Coastline Evolution Model 2D (CEM2D) is free software: you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by.
// the Free Software Foundation, either version 3 of the License.
//
// You should have received a copy of the GNU General Public License
// along with this program.  If not, see <https://www.gnu.org/licenses/>.
 
//
// The Coastline Evolution Model 2D is a modified version of the Coastline Evolution Model (CEM), originally developed by originally developed by
// Ashton et al. (2001), Ashton and Murray (2006) and Valvo et al. (2006)
//
//
// Working copy: reorganized into partial classes on 2026-12-03; method bodies unchanged.

using System.IO;
using System;
using System.Drawing;
using System.Collections;
using System.ComponentModel;
using System.Windows.Forms;
using System.Data;
using System.Text;
using System.Net;
using System.Xml;
using System.Text.RegularExpressions;
using System.Linq;
using System.Drawing.Drawing2D;
using System.Collections.Generic;


namespace CEM1
{
    public partial class Form1
    {
        private System.Drawing.Bitmap m_objDrawingSurface;

        //JMW
        [System.Runtime.InteropServices.DllImport("gdi32.dll")]
        public static extern long BitBlt(IntPtr hdcDest, int nXDest, int nYDest, int nWidth, int nHeight, IntPtr hdcSrc, int nXSrc, int nYSrc, int dwROP);

        private System.ComponentModel.IContainer components;

        //Jorge variables
        public static double sedOut = 0;                //amount of sediment at outlet, plotted
        public static double waterOut = 0;              //amount of water at outlet, plotted
        public static int plotType = 0;
        public static double magnifyValue = 0;
        public static int updateClick = 0;
        private double[] zoomFactor = { .25, .33, .50, .66, .80, 1, 1.25, 1.5, 2.0, 2.5, 3.0 };
        private double[] contrastFactor = { 1, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 2.8, 3 };
        private double contrastMultiplier = 0;
        public int imageCount = 0;
        public int imageCount2 = 1;
        public string kml = "";
        public string KML_FILE_NAME = "animation\\animation.kml";
        int save_time2, save_interval2 = 0;
        public string startDate, kmlTime;
        public DateTime googleTime;
        public string[] DateArray;
        public string[] DateArray2;
       
        
        // toms global variables
        const Single g = 9.81F;
        const Single kappa = 0.4F;
        double time_1=1;
        double save_time=0;
        int input_type_flag=0;                          // 0 is water input from points, 1 is input from hydrograph or rainfall file.
        double saveinterval=1000;
        int counter=0;
        Timer gameClock;
        int xmax, ymax;
        double xll, yll;
        const int ACTIVE_FACTOR=1;
        const int TRUE = 1;
        const int FALSE = 0;
        double DX=5;
        double root=7.07;
        double fiveroot=10.04;
        double time_factor;
        double baseflow=0.00000005;                     //end of hyd model variables usually 0.0000005 changed 2/11/05
        public static double cycle=0;
        double init_cycle=0;
        double output_file_save_interval=60;
        int graphics_scale = 5;                         // value that controls the number of bmp pixels per model pixel for the output images.
        
        // Gez
        double tx = 60;

        // MJ global vars
        int[] deltaX = new int[9] {0,0,1,1,1,0,-1,-1,-1};
        int[] deltaY = new int[9] {0,-1,-1,0,1,1,1,0,-1};

        double hue = 360.0;             // Ranges between 0 and 360 degrees
        double sat = 0.90;              // Ranges between 0 and 1.0 (where 1 is 100%)
        double val = 1.0;               // Ranges between 0 and 1.0 (where 1 is 100%)
        double red = 0.0;
        double green = 0.0;
        double blue = 0.0;

        string[] inputheader;           //Read from ASCII DEM <JOE 20050605>
        string basetext = "Modified Coastline Evolution Model (CEM)";
        private Graphics mygraphics;


        // CM CEM Variables
        const double pi = 3.141592654;
        double radtodeg = 180 / pi;                                     // Transform rads to degrees

        // Time Check
        TimeSpan startTime = DateTime.Now.TimeOfDay;
        TimeSpan endTime;
        TimeSpan speed;

        // Setup
        int TimeStepValue = 1;                                          // days - reflects rate of sediment transport per time step
        double StopAfter;                                               // Stop after what number of time steps 
        int seed = 1;                                                   // random seed:  control value = 1 completely random = -999
        char StartFromFile;                                             // start from saved file?
        char InitialiseFile = 'n';                                      // use a file to initialise run? Over rides setup data
        string[] readcontrolname = new string[] { "INPUT_FILES/CEM_control.dat" };
        double[] ControlFileIn = new double[20];                        // Initialisation data read from file
        int NoPauseRun = 1;                                             // Disbale PauseRun subroutine
        string ConfigName = null;                                       // Name of default ConfigFile (blank!)
        int Resuldata_freq = 3650; 

        // Dimensions - periodic boundary/display
        int xDisplayStart;
        int xDisplayEnd;
        int pbEnd;        
        static int CellWidth = 100;                                     // size of cells (meters)
        static int MaxBeachLength;                                      // maximum length of arrays that contain beach data at each time step
        
        //DEM From File
        string fileContent_DEM;                                         // Used to read entire DEM file
        string[] fileSplit;
        double coastrotation = 0;                                       // Angle (deg) used to align coastline with real wave climate
        string DEMFilePath;// = Directory.GetCurrentDirectory() + "/INPUT_FILES/CEM_PertShort.dat"; // File path for loaded DEM

        int InitBeach = 25;                                             // cell where intial conditions changes from beach to ocean
        int InitRock = 5;                                               // cell where initial conditions change from beach to rock LMV

        int InitCType;                                                  // 0: normal (columns/blocks), 1: wiggly, 2: one block
        int InitialDepth = 10;                                          // theoretical depth in meters of continental shelf at x = InitBeach
        int InitialPert;                                                // Start with a bump? if =1-->square pert, if =2-->pointy pert
        int DiffusiveHump = 0;                                          // Shoreline is sinusoidal LMV  
        int InitialSmooth = 0;                                          // Smooth starting conditions (1=smooth 0=rough))
        int InitialSmoothRock = 1;                                      // Smooth rock interface starting conditions LMV (1=smooth 0=rough) 
   
        // Waves
        int WaveIn;                                                     // Input Wave Distribution file: no = 0, binned file = 1, angle/period/height file = 2, manualentry = 3
        double WaveAngle;                                               // wave angle for current time step
        double OffShoreWvHt = 1.7;                                      // meters 
        double Period = 8.0;                                           // seconds
        double Asym;                                             // fractional portion of waves coming from positive (left) direction 
        double Highness;                                         // .5 = even dist, > .5 high angle domination.
        double Duration = 1;                                            // Number of time steps calculations loop at same wave angle
        double waveheightchange = 1;                                    // Factor applied to the input wave height; 1 = no change, 0.5 = half wave height, and 2 = double wave height
        double waveperiodchange = 1;                                    // Factor applied to the input wave period; 1 = no change, 0.5 = half wave period, and 2 = double wave period
        string readwavename;
        string realWave_Content;                                        // Used to read entire real wave file
        string[] realWave_Split;
        int Wavecount = 0;                                              // Used to count cycle through wave data from file                     
        int NumWaveBins;                                                // For Input Wave - number of bins
        double[] WaveMax = new double[36];                              // Max Angle for specific bin
        double[] WaveProb = new double[36];                             // Probability of Certain Bin
        double WaveAngleIn;
        double WaveHeightIn;
        double WavePeriodIn;

        // Tides
        int DoTides;                                                    // Run with tides = 1, run without tides = 0
        double WaterLevel;                                              // What height is the tide?
        double HighWaterHeight;                                         // Level of HighTide
        double[] WLArray;
        int WLCount = -1;

        // SLR
        int DoSLR;                                                      // Run with SLR = 1, run without SLR = 0
        double SLR;                                                     // Amount of SLR
        int SLRrate;                                                 // Period over which SLR rises
        double[] SLRArray;                                              // Stores incremental SLR over x years
        int SLRCount = -1;

        // Weathering/Erosion
        int MaxFillCell = 1;                                            // Value representing that a cell if 100% full of material - Used as an indicator to see if a cell is 100% Full
        const int NumberChunk = 0;                                      // Number of chunks of rock in alongshore direction with different weathering rates LMV 
        int ChunkLength;                                                // Alongshore length of a chunk of fast or slow weathering rock LMV (used to be xmax/NumberChunk)
        double NoWeathering;                                            // weathering of rock only occurs below this amt of sed cover (vert equiv in meters) LMV */
        double SlowWeatherCoeff;                                        // Weathering rate of slow rock e.g. 0.5 = slow weathering, 1/2 as fast LMV 
        double FastWeatherCoeff;                                        // Weathering rate of fast rock e.g. 2 = fast weathering, 2 times faster than normal LMV 
        double PercentFineFast;                                         // Percent of fast weathering rock lost because it is too fine to stay in nearshore LMV 
        double PercentFineSlow;                                         // Percent of slow weathering rock lost because it is too fine to stay in nearshore LMV 
        double ErosionRatePerYear;                                      // Amount of erosion to TotalBeachCells in m/year LMV
        double CurrentPercentFine = 0;
        double CliffHeight = 0;                                         // Average cliff height in (m)

        // Shoreface
        double ShelfSlope = 0.1;                                      // slope of continental shelf 
        double ShorefaceSlope = 0.01;                                   // for now, linear slope of shoreface
        int DepthShoreface = 10;                                        // minimum depth of shoreface due to wave action (meters)
        int MaxDist = 50;

        // Overwash Parameters
        int OWType = 0;                                                 // Overwash - 0 = use depth array, 1 = use geometric rule 
        double CritBWidth = 350.0;                                      // Overwash - width barrier maintains due to overwash (m) important scaling parameter! 
        int InitBWidth = 4;                                             // Overwash - initial minimum width of barrier (Cells) 
        double OWMinDepth = 0.01;                                        // Overwash - littlest overwash of all 
        int OWflag = 0;                                                 // A debugging flag for overwash routines 
        double MaxOver = 0.01;                                          // Maximum overwash step size (enforced at back barrier) 
        double OverwashLimit = 60;                                      // Don't do over wash if the angle is > 60 degrees 
        double[,] CellDepth;                                            // Depth array

        // Beach
        int TimeToSweepFullBeach = 50;                                  // Spacing of full beach sweep for each rock cell i=0:TotalBeachCells LMV
        int LookDist = 10;                                              // For short rock to beach sweep, +- number of beach cells to look at LMV 
        double BigDistanceToBeach = 1000.0 * CellWidth;                 // Used to find minimum distance to beach in rock to beach sweep LMV
        double MassInitial;                                             // For conservation of mass calcs
        double MassCurrent;  
       
        // Find Beach/Rock - Draw the 'Coast'
        int FindStart;                                                  // Used to tell FindBeach at what Y value to start looking
        int FindRockStart;                                              // Used to tell FindRock at what Y value to start looking LMV
        int NextX;                                                      // Global variables used to iterate FindNextCell in global array
        int NextY;                                                      // Would've used pointer but wouldn't work
        int BehindX;
        int BehindY;
        int BehindRockX;
        int BehindRockY;
        int NextRockX;                                                  // Global variables used to iterate FindNextRockCell in global array LMV
        int NextRockY;
        int TotalBeachCells;                                            // Number of cells describing beach at particular iteration
        int TotalRockCells;                                             // Number of cells describing rock at an iteration LMV
        char FellOffArray;                                              // Flag used to determine if accidentally went off array
        char FellOffRockArray;                                          // Flag used to determine if accidentally went off rock array LMV
        int FindCellError = 5;                                          // if we run off of array, how far over do we try again?

        //Shadow
        double ShadowStepDistance = 0.2;                                // step size for shadow cell checking
        int ShadowYMax;                                                 // used to determine maximum extent of beach cells

        // Sources and Sinks
        int HaveSinks;                                                  // include sediment sinks in model run?  0 no, 1 yes
        int NumSinks;
        int ColumnSinks;                                                // if this is turned on, X vector is disregarded and a sink is considered to span a whole column
        int[] SinkY;                                                    // a sink is a cell that is routinely emptied (if it is on the beach)
        int[] SinkX;
        double Sinkiness;                                               // fractional value determines chance that sediment in the sink is deleted
        int NumSources;
        int ColumnSources;                                              // if this is turned on, X vector is disregarded and a sink is considered to span a whole column
        int[] SourceY;                                                  // a source cell when on beach
        int[] SourceX;

        //Age Cells
        int AgeMax = 1000000;                                           // Maximum 'age' of cells - loops back to zero
        int AgeUpdate = 10;                                             // Time space for updating age of non-beach cells

        // Save
        int SaveFrequency;                                              // Counter interval to save image
        int SaveDEM = 1;
        int SaveSpacing;                                                // space between saved files
        string savefilename;              
        char Metadata = 'y';                                            // Create a metadata file?
        string[] metasavename = new string[] { "OUTPUT_FILES/Metadata.out" };        // array size was originally 24?        
        char Wavedata = 'y';                                            // Create a wavedata file?
        string wavesavename; 
        int SaveImage = 1;                                              // Save as PNG image?        
        int StartSavingAt = 0;                                          // Number to start saving at
        int SaveFile = 2;                                               // 1 = line output, 2 = array output
        int SaveAge = 0;                                                // Save/update age of cells?
        int SaveLine = 0;                                               // Save line instead of whole array?           
        
        int SandOutCol = 150;                                           // save the amount of sand in the cells of this column at each time step
        //double SandAmount = 0;                          
        string[] sandamountsave = new string[] { "SandAmount.out" };
        double TotalVolumePerIt;                                        // Counts how much sediment is moved across the entire area on each iteration
        //string MovedSedVolPath = "OUTPUT_FILES/MovedSedVol.dat";          

        // Overall Shoreface Configuration Arrays
        int[,] AllBeach;                                                // Flag indicating of cell is entirely beach - 1 = yes, 0 = no 
        int[,] AllRock;                                                 // Flag indicating if cell is entirely rock LMV
        double[,] PercentFullSand;                                      // Fractional amount of cell full of sediment LMV
        double[,] PercentFullRock;                                      // Fractional amount of a cell full of rock LMV  
        char[,] TypeOfRock;                                             // Array to control weathering rates of rock along the beach LMV
        int[,] Age;                                                     // Age since cell was deposited          
        bool[,] AboveTideOLD;                                           // Flag indicating if a cell is above the tide mark - OLD WAY!! Not
        int[,] AboveWater;                                              // Is cell above water mark? 1 = yes, 0 = no (WaterHeight)

        int[,] ShorelineCell;                                           // 1 = yes, 0 = no                                             
        int[,] Linear_Shoreline;

        // Computational Arrays (determined for each time step)
        int[] X;                                                        // X Position of ith beach element
        int[] Y;                                                        // Y Position of ith beach element
        int[] initialX;
        int[] initialY;
        int[] XBehind;                                                  // Cell that is "behind" X[i] LMV 
        int[] YBehind;                                                  // Cell that is "behind" Y[i] LMV 
        int[] XRock;                                                    // X Position of ith rock element LMV
        int[] YRock;                                                    // Y Position of ith rock element LMV
        int[] XRockBehind;                                              // Cell that is "behind" XRock[i] LMV
        int[] YRockBehind;                                              // Cell that is "behind" YRock[i] LMV
        char[] InShadow;                                                // Is ith beach element in shadow? 
        double[,] InShadow_domain;
        double[] ShorelineAngle;                                        // Angle between cell and right (z+1) neighbor
        double[] SurroundingAngle;                                      // Angle between left and right neighbors 
        char[] UpWind;                                                  // Upwind or downwind condition used to calculate sediment transport
        double[] VolumeIn;                                              // Sediment volume into ith beach element
        double[] VolumeOut;                                             // Sediment volume out of ith beach element
        double[] VolumeAcrossBorder;                                    // Sediment volume across border of ith beach element in m^3/day LMV                                                                
        double[] ActualVolumeAcross;                                    // Sediment volume that actually gets passed across border LMV - amount sed is limited by volumes across border upstream and downstream
        char[] DirectionAcrossBorder;                                   // Flag to indicate if transport across border is L or R LMV
        char[] FlowThroughCell;                                         // Is flow through ith cell Left, Right, Convergent, or Divergent LMV
        double[] DistanceToBeach;                                       // Distance in meters from rock to beach LMV
        double[] MinDistanceToBeach;                                    // From a rock cell j, min distance (in meters) to closest beach LMV
        int[] ClosestBeach = new int[MaxBeachLength];                   // i position of closest rock to beach LMV
        double[] AmountWeathered;                                       // Amount of rock weathered from rock cell j LMV
        
        // Depth
        double Depth;                                                   // Depth of current cell            
        double Distance;                                                // distance from shore to intercept of equilib. profile and overall slope (m)
        double Yintercept;                                              // Y position of intercept of equilib. profile and overall slope
        double DepthEffective;                                          // depth at x intercept, Brad: where slope becomes < equilib slope, so sand stays piled against shoreface
        
        // CM - Adding elevation volumes
        int[,] LowestX;                                                 // X position of lowest neighbour 
        int[,] LowestY;                                                 // Y position of lowest neighbour
        double CriticalAngle = 34;                                      // Specified Angle of Repose
        double[,] SedimentChange;                                       // Used to keep track of sed. vol. added and removed from each cell during diffusion
        double[,] VolumeChange; 
        double[,] DepthEffectiveArray;
        double heighestElev = 0;
        double WDThreshold = 0.005;                                      // Wet/Dry Threshold - Amount cell needs to be above/below water level for it to be entirely above/below based on local SFS

        double TotalSediment = 0;                                       // Total amount of sediment in the DEM at the start of the simulation
        double[] Angle_1;

        // CM - Graphics
        double zElevMin;
        double zElevMax;
        double zDepthvMin;
        double zDepthMax;

        // CM - 2D structure
        double[,] Elevation;                                            // Elevation of beach
        double[,] WaterDepth0;                                          // Water depth from DEM (ref: 0m)
        double[,] DepthShelf;                                           // Depth from '0' to Shelf
        double[,] DomainDepthCS;                                        // Depth to domain bottom from continental shelf
        double maxDomainDepth;                                                      // Used as a reference point for elevation, cell depth etc (contant flat)
        double[,] DepthShelfMaterial;                                   // Depth of material to shelf from 0 level (will sometimes be same as depthShelf)
        double[,] TElevationCS;                                         // Total elevation of material from continental shelf (used to work out volume!)
        double[,] TElevationDomain;                                     // Total elevation of material from bottom of the domain (used to work out above/below water)
        double[,] Volume;                                               // Volume of material in each cell
        double[,] OriginalVol;
        double[,] PreviousVolume; 
        double TotalVolumeStart = 0;
        double TotalVolAboveStart = 0; 
        double TotalVolumeEnd = 0;
        double TotalVolAboveEnd = 0;
        int[] XSt;
        int[] YSt;
        double WetDryThreshold;                                         // Hight of cell above/below water to consider it a wet/dry cell

        int[] direction;                                                // 1 = Top   2 = Top right  3 = Right  4 = Bottom Right  5 = Bottom  6 = Bottom left  7 = Left  8 = Top Left
        int[] numCells;                                                 // How many cells from the coastline do we extend out for the shoreface slope?
        double[] localSFS;

        // Recording Output Data
        double Vol_Wet = 0;
        double Cells_Wet = 0;
        double Vol_Dry = 0;
        double Cells_Dry = 0;

        double Start_Vol_Wet = 0;
        double Start_Cells_Wet = 0;
        double Start_Vol_Dry = 0;
        double Start_Cells_Dry = 0;

        // Batch
        static int Restart_count;                                       // Counter for restart loop
        static int autorestart = 1;                                     // 1 = yes autorestart, 0 = no autorestart
        static int maxRuns = 1;
        
        
        // De-bugging Parameters
        int debug0 = 0;         // misc. printf's--don't leave them in
        int debug1 = 0;         // Find Next Beach Cell 
        int debug1a = 0;        // Find Next Rock Cell LMV
        int debug1b = 0;        // More find next cell LMV
        int debug1c = 0;        // More find next rock cell LMV
        int debug2 = 0;         // Shadow Routine
        int debug2a = 0;        // In-Depth Shadow Results 
        int debug2b = 0;        // More shadow results 
        int debug3 = 0;         // Determine Angles 
        int debug4 = 0;         // Upwind/Downwind 
        int debug5 = 0;         // Sediment Transport Decisions
        int debug6 = 0;         // Sediment Trans Calculations 
        int debug6a = 0;        // Volume In/Out/AcrossBorder LMV 
        int debug7 = 0;         // Transport Sweep (move sediment) 
        int debug7a = 0;        // Slope Calcs
        int debug8 = 0;         // Full/Empty 
        int debug80 = 0;        // Temp Full 
        int debug8a = 0;        // More Full/Empty LMV
        int debug9 = 0;         // FixBeach 
        int debug9a = 0;        // More FixBeach LMV 
        int debug10 = 0;        // Distance to Beach LMV
        int debug11 = 0;        // Min Distance to Beach & Closest Beach LMV 
        int debug12 = 0;        // Weathering Rate LMV 
        int debug12a = 0;       // Percent Fines lost LMV 
        int debug13 = 0;        // Sed Flow LMV
        int debug14 = 0;        // Actual Volume Across Border & PFS LMV
        int debug15 = 0;        // Erosion Rate per Year LMV
        int debug16 = 0;        // Total Percent Full LMV 
        int debug17 = 0;        // graphics stuff 
        int debug18 = 0;        // reading wave data AB
        int debugNearest = 0;   // graphs a pixel at nearest beach cell to a given rock cell (for weathering)
        string DebugFilePath = "OUTPUT_FILES/DebugFile.out";                  // Debugs above write to this file
        string TestFilePath = "OUTPUT_FILES/TestFile.out";                    // Used to print values for quick checks/debugging
        int FlasgLandslide = 0;

        double lost = 0;
        int hit = 0;
        int FlowZeroCount = 0;


        // END CM CEM Variables //



        //Buttons and Menus
        private System.Windows.Forms.Button loadDataButton;
        private System.Windows.Forms.MainMenu mainMenu1;
        private System.Windows.Forms.MenuItem menuItemFile;
        private System.Windows.Forms.MenuItem menuItemFileOpen;
        private System.Windows.Forms.MenuItem menuItemFileSave;
        private System.Windows.Forms.MenuItem menuItemFileSaveAs;
        private System.Windows.Forms.StatusBar statusBar1;
        private System.Windows.Forms.StatusBarPanel IterationStatusPanel;
        private System.Windows.Forms.StatusBarPanel TimeStatusPanel;
        private System.Windows.Forms.StatusBarPanel QwStatusPanel;
        private System.Windows.Forms.StatusBarPanel QsStatusPanel;
        private System.Windows.Forms.StatusBarPanel InfoStatusPanel;
        private System.Windows.Forms.StatusBarPanel waveAnglePanel;
        private System.Windows.Forms.Button startButton;
        private System.Windows.Forms.Button quitSaveButton;
        private System.Windows.Forms.Button updateGraphicsButton;
        private System.Windows.Forms.Panel UpdateGraphPanel;
        private Smallwisdom.Windows.Forms.ZoomPanImageBox zoomPanImageBox1;
        private TrackBar trackBar1;
        private GroupBox Graphic_ContrastSlider;
        private Label ContrastLab;
        private GroupBox ZoomSlider;
        private Label ZoomLab;
        private TrackBar trackBar2;
        private CheckBox ViewTabsCheck;
        private Button pauseButton;
        private Button resumeButton;
        private OpenFileDialog openFileDialog1;
        private TabPage DescriptionTab;
        private TabPage WaveTab;
        private TextBox WPLoadTB;
        private TextBox WALoadTB;
        private TextBox WHLoadTB;
        private TextBox WPeriodTB;
        private TextBox WAngleTB;
        private TextBox WHeightTB;
        private TextBox WaveFileTB;
        private Label WPLoadLab;
        private Label WALoadLab;
        private Label WHLoadLab;
        private Label ManWavLabel;
        private CheckBox ManWavTick;
        private Label WavSourceTitle;
        private Label ManWavTitle;
        private Label LoadWaveTitle;
        private Label BinnedLabel;
        private CheckBox BinnedTick;
        private Label WaveTickLabel;
        private CheckBox WaveFileTick;
        private Label WPeriodLabel;
        private Label WAngleLabel;
        private Label WHeightLabel;
        private Button WaveBrowseButton;
        private Label WaveFileLabel;
        private Microsoft.VisualBasic.PowerPacks.ShapeContainer shapeContainer2;
        private Microsoft.VisualBasic.PowerPacks.LineShape lineShape2;
        private TabPage DEMTab;
        private Label DEMDimTitle;
        private Label DEMSourceTitle;
        private TextBox RowsTB;
        private Label RowLabel;
        private Label ColLabel;
        private TextBox ColumnTB;
        private Label BlockLabel;
        private CheckBox BlockTick;
        private Label WigglyLabel;
        private CheckBox WigglyTick;
        private Label NormLabel;
        private CheckBox NormTick;
        private Label CompDEMLabel;
        private CheckBox CompDEMTick;
        private Label DEMLabel;
        private CheckBox DEMTick;
        private Button DEMBrowseButton;
        private TextBox DEMTextBox;
        private Microsoft.VisualBasic.PowerPacks.ShapeContainer shapeContainer1;
        private Microsoft.VisualBasic.PowerPacks.LineShape lineShape1;
        private TabControl MainWindowTabs;
        private TabPage TideTab;
        private TextBox LowTideTB;
        private Label LowTideLab;
        private TextBox HighTideTB;
        private Label HighTideLab;
        private TabPage ErosionTab;
        private TextBox ErosRateTB;
        private Label ErosRateLab;
        private TextBox SlowWeatherTB;
        private Label SlowWeatherLab;
        private TextBox RockWeatherTB;
        private Label RockWeatherLab;
        private TextBox PercentSlowTB;
        private Label PercentSlowLab;
        private TextBox PercentFastTB;
        private Label PercentFastLab;
        private TextBox FastWeatherTB;
        private Label FastWeatherLab;
        private TabPage SourceSinkTab;
        private Label WeatheringTitle;
        private Label ErosionTitle;
        private Microsoft.VisualBasic.PowerPacks.ShapeContainer shapeContainer3;
        private Microsoft.VisualBasic.PowerPacks.LineShape lineShape4;
        private Label SinksTab;
        private Label SourcesTab;
        private TextBox NumSourceTB;
        private Label NumSourceLab;
        private Microsoft.VisualBasic.PowerPacks.ShapeContainer shapeContainer4;
        private Microsoft.VisualBasic.PowerPacks.LineShape lineShape5;
        private TextBox NumSinkTB;
        private Label NumSinkLab;
        private CheckBox SinkTick;
        private Label SinkTickLab;
        private CheckBox SourceTick;
        private Label SourceTickLab;
        private CheckBox ColSinkTick;
        private Label ColSinkLab;
        private TextBox YSinkTB;
        private Label YSinkLab;
        private TextBox XSinkTB;
        private Label XSinkLab;
        private TextBox YSourceTB;
        private Label YSourceLab;
        private TextBox XSourceTB;
        private Label XSourceLab;
        private CheckBox ColSourceTick;
        private Label ColSourceLab;
        private TextBox SinkinessTB;
        private Label SinkinessLab;
        private ToolTip CoordTT;
        private Label DoTidesLabel;
        private CheckBox DoTidesTick;
        private Button SeeTabsButton;
        private TabPage Outputs;
        private TextBox DescripTB;
        private MenuItem menuItemGraphics;
        private MenuItem menuItemGraphicsRock;
        private MenuItem menuItemGraphicsSand;
        private MenuItem menuItemGraphicsXY;
        private MenuItem menuItemGraphicInitialXY; 
        private TextBox SaveFreqTB;
        private Label SaveFreqLab;
        private TextBox OutputNameTB;
        private Label OutputNameLab;
        private Label label1;
        private Label orText;
        private Label InitPertLab;
        private CheckBox InitPertTick;
        private Label PertLab;
        private CheckBox PertTick;
        private TextBox RunLengthTB;
        private Label RunLengthLab;
        private MenuItem menuItemGraphicDepth;
        private MenuItem menuItemGraphicVolume;
        private Label SLRTitle;
        private Label TidesTitle;
        private Microsoft.VisualBasic.PowerPacks.ShapeContainer shapeContainer5;
        private Microsoft.VisualBasic.PowerPacks.LineShape lineShape6;
        private TextBox SLR_TB;
        private Label SLRLab;
        private Label DoSLRLab;
        private CheckBox DoSLRTick;
        private TextBox RateSLR_TB;
        private Label RateSLRLab;
        private Label UALab;
        private CheckBox UA_WaveTick;
        private MenuItem menuItemShadow;
        private TextBox AsymTB;
        private TextBox HighTB;
        private Label AsymLab;
        private Label HighLab;
        private Label label2;
        private Microsoft.VisualBasic.PowerPacks.LineShape lineShape3;
        private Label label3;
        private Label StepSLR_Lab;
        private CheckBox StepSLR_Tick;
        private Button SandOutputButton;

    }
}

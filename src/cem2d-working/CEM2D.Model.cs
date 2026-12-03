 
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
        private void initialise()
        {
            this.InfoStatusPanel.Text = "Initialising...";

            DEMFilePath = Directory.GetCurrentDirectory() + "/INPUT_FILES/" + DEMTextBox.Text;

            //Setup
                //StartFromFile?
            if (DEMTick.Checked == true)
            {
                StartFromFile = 'y';
            }
            else if (DEMTick.Checked == false)
            {
                StartFromFile = 'n';
            }

                //InitCType - 0: normal (columns/blocks), 1: wiggly, 2: one block
            if (NormTick.Checked == true)
            {
                InitCType = 0;
            }
            else if (WigglyTick.Checked == true)
            {
                InitCType = 1;
            }
            else if (BlockTick.Checked == true)
            {
                InitCType = 2;
            }
            else if (PertTick.Checked == true)
            {
                InitCType = 0;
                InitialPert = 1;
            }
            else if (InitPertTick.Checked == true)
            {
                InitCType = 0;
                InitialPert = 3;
            }
            else
            {
                InitCType = -999;
                InitialPert = 0;
            }

                //xmax ymax
            if (StartFromFile == 'y')
            {
                int z;
                string[] lineArray2;
                int sp;

                inputheader = new string[6];
                
                //read headers (lines 0 - 5)
                StreamReader sr = File.OpenText(DEMFilePath);

                for (z = 1; z <= 6; z++)
                {
                    inputheader[z - 1] = sr.ReadLine();
                }
                sr.Close();

                // get xmax, ymax and DX from input headers                                
                lineArray2 = inputheader[0].Split(new char[] { ' ' });  // Number of Columns
                sp = 1;
                while (lineArray2[sp] == "") sp++;
                xmax = int.Parse(lineArray2[sp]);

                lineArray2 = inputheader[1].Split(new char[] { ' ' });  // Number of Rows
                sp = 1;
                while (lineArray2[sp] == "") sp++;
                ymax = ((int.Parse(lineArray2[sp])));

                lineArray2 = inputheader[2].Split(new char[] { ' ' });  // xllcorner
                sp = 1;
                while (lineArray2[sp] == "") sp++;
                xll = double.Parse(lineArray2[sp]);

                lineArray2 = inputheader[3].Split(new char[] { ' ' });  // yllcorner
                sp = 1;
                while (lineArray2[sp] == "") sp++;
                yll = double.Parse(lineArray2[sp]);

                //lineArray2 = inputheader[4].Split(new char[] { ' ' });  // cell size
                //sp = 1;
                //while (lineArray2[sp] == "") sp++;
                //DX = int.Parse(lineArray2[sp]);
                //root = (Math.Sqrt(Math.Pow(DX, 2) + Math.Pow(DX, 2)));
                //fiveroot = (Math.Sqrt(Math.Pow(DX, 2) + Math.Pow(DX, 2)));

                //Trying to test why changing cell width makes a big difference in NEW model
                DX = CellWidth;
                root = (Math.Sqrt(Math.Pow(DX, 2) + Math.Pow(DX, 2)));
                fiveroot = (Math.Sqrt(Math.Pow(DX, 2) + Math.Pow(DX, 2)));
            }
            else if (StartFromFile == 'n')
            {
                xmax = Convert.ToInt32(this.ColumnTB.Text);
                ymax = Convert.ToInt32(this.RowsTB.Text);
                xll = 0;
                yll = 0;
                DX = CellWidth;
                root = (Math.Sqrt(Math.Pow(DX, 2) + Math.Pow(DX, 2)));
                fiveroot = (Math.Sqrt(Math.Pow(DX, 2) + Math.Pow(DX, 2)));
            }


            // Create a drawing surface with the same dimensions DEM
            m_objDrawingSurface = new Bitmap((xmax*2) * graphics_scale,
              ymax * graphics_scale, System.Drawing.Imaging.PixelFormat.Format24bppRgb);
            save_interval2 = 1000;
            save_time2 = save_interval2;
            root = (Math.Sqrt(Math.Pow(DX, 2) + Math.Pow(DX, 2)));
            fiveroot = (Math.Sqrt(Math.Pow(DX, 2) + Math.Pow(DX, 2)));
            init_cycle = cycle;
            tx = output_file_save_interval;
        
            
            // Dimensions - periodic boundary/display
            xDisplayStart = xmax / 2;
            xDisplayEnd = (3 * xmax) / 2;
            pbEnd = xmax*2;
 

            // Tides
            Highness = 1 - Highness;                                                        //Compensate for highness error
            if (DoTidesTick.Checked == true)
            {
                DoTides = 1;
                WaterLevel = Convert.ToDouble(this.LowTideTB.Text);                     // What height is the tide?
                HighWaterHeight = Convert.ToDouble(this.HighTideTB.Text);                   // Level of HighTide

                int Rate = 4380; //Convert.ToInt32(Math.Floor(HighWaterHeight) * 2);                    // How many iterations to get from low to high water?
                double WLIncrement = HighWaterHeight / Rate;                                // How much does the water need to raise on each iteration?
                WLArray = new double[(Rate * 2) + 1];
                double WLValue = WaterLevel;

                for (int x = 0; x <= Rate; x++)
                {
                    WLArray[x] = WLValue;
                    WLValue += WLIncrement;
                }
                WLValue -= WLIncrement;
                for (int x = Rate + 1; x < WLArray.Length; x++)
                {
                    WLValue -= WLIncrement;
                    WLArray[x] = WLValue;
                    if (x == WLArray.Length - 1)
                    {
                        WLArray[x] = WaterLevel;
                    }
                }
            }
            else if (DoTidesTick.Checked == false)
            {
                DoTides = 0;
            }

            if (DoSLRTick.Checked == true)
            {
                DoSLR = 1;

                SLR = Convert.ToDouble(this.SLR_TB.Text);
                SLRrate = (Convert.ToInt32(this.RateSLR_TB.Text) * 365);                

                if (StepSLR_Tick.Checked == false)
                {
                    double SLRIncrement = SLR / SLRrate;
                    SLRArray = new double[SLRrate + 1];

                    double SLRValue = 0;

                    for (int x = 0; x <= SLRrate; x++)
                    {
                        SLRArray[x] = SLRValue;
                        SLRValue += SLRIncrement;
                    }
                } 
                else if (StepSLR_Tick.Checked == true)
                {
                    double SLRIncrement = SLR;
                    SLRArray = new double[Convert.ToInt32(this.RunLengthTB.Text) + 1];

                    double SLRValue = 0;

                    for (int x = 0; x <= Convert.ToInt32(this.RunLengthTB.Text); x++)
                    {
                        if (x % SLRrate == 0 && x > 0)
                        {
                            
                            SLRValue += SLRIncrement;
                        }
                        SLRArray[x] = SLRValue;
                    }
                }           
            }
            else
            {
                DoSLR = 0;
            }


            // Waves - NEED TO LOOK AT WAVE = 0?
            if (autorestart == 0)
            {
                if (ManWavTick.Checked == true)
                {
                    WaveIn = 3;
                }
                else if (WaveFileTick.Checked == true && BinnedTick.Checked == false)
                {
                    WaveIn = 2;
                }
                else if (BinnedTick.Checked == true)
                {
                    WaveIn = 1;
                    ReadWaveIn();                                                           // Initialise WaveMax and WaveProb
                }
                else if (UA_WaveTick.Checked == true)
                {
                    WaveIn = 0;
                    Asym = Convert.ToDouble(this.AsymTB.Text);                               // fractional portion of waves coming from positive (left) direction 
                    Highness = Convert.ToDouble(this.HighTB.Text);                           // .5 = even dist, > .5 high angle domination.
                    Highness = 1 - Highness;
                }
            }

            // Erosion
            NoWeathering = Convert.ToDouble(this.RockWeatherTB.Text);                   // weathering of rock only occurs below this amt of sed cover (vert equiv in meters) LMV */
            SlowWeatherCoeff = Convert.ToDouble(this.SlowWeatherTB.Text);               // Weathering rate of slow rock e.g. 0.5 = slow weathering, 1/2 as fast LMV 
            FastWeatherCoeff = Convert.ToDouble(this.FastWeatherTB.Text);               // Weathering rate of fast rock e.g. 2 = fast weathering, 2 times faster than normal LMV 
            PercentFineFast = Convert.ToDouble(this.PercentFastTB.Text);                // Percent of fast weathering rock lost because it is too fine to stay in nearshore LMV 
            PercentFineSlow = Convert.ToDouble(this.PercentSlowTB.Text);                // Percent of slow weathering rock lost because it is too fine to stay in nearshore LMV 
            ErosionRatePerYear = Convert.ToDouble(this.ErosRateTB.Text);
            ChunkLength = xmax;


            // Shadow
            ShadowYMax = ymax;


            // Sinks
            if (SinkTick.Checked == true) 
            {
                // Have Sinks?
                HaveSinks = 1;                                                          // yes
                NumSinks = Convert.ToInt32(this.NumSinkTB.Text);                        // Number of Sinks

                //Sinkiness
                if (string.IsNullOrWhiteSpace(this.SinkinessTB.Text))
                {
                    Sinkiness = 0;
                }
                else
                {
                    Sinkiness = ((Convert.ToDouble(this.SinkinessTB.Text)) / 100);      // fractional value determines chance that sediment in the sink is deleted
                }

                //XYSink
                string XSinkInput = XSinkTB.Text;
                XSinkInput = XSinkInput.Replace("\r\n", " ");
                XSinkInput = XSinkInput.Replace("\t", " ");
                XSinkInput = XSinkInput.Replace(",", " ");
                XSinkInput = Regex.Replace(XSinkInput, @"\s+", " ");
                XSinkInput = XSinkInput.Trim();
                string[] XSinkInput_Split = XSinkInput.Split(' ');
                SinkX = new int[XSinkInput_Split.Length];
                int x;

                for (x = 0; x < XSinkInput_Split.Length; x++)
                {
                    SinkX[x] = Convert.ToInt32(XSinkInput_Split[x]);
                }

                // Column Sink?
                if (ColSinkTick.Checked == true)
                {
                    ColumnSinks = 1;                                                    // Sink spans whole column
                }
                else if (ColSinkTick.Checked == false)
                {
                    ColumnSinks = 0;

                    string YSinkInput = YSinkTB.Text;
                    YSinkInput = YSinkInput.Replace("\r\n", " ");
                    YSinkInput = YSinkInput.Replace("\t", " ");
                    YSinkInput = Regex.Replace(YSinkInput, @"\s+", " ");
                    YSinkInput = YSinkInput.Replace(",", " ");
                    YSinkInput = YSinkInput.Trim();
                    string[] YSinkInput_Split = YSinkInput.Split(' ');
                    SinkY = new int[YSinkInput_Split.Length];
                    int y;

                    for (y = 0; y < YSinkInput_Split.Length; y++)
                    {
                        SinkY[y] = Convert.ToInt32(YSinkInput_Split[y]);
                    }
                }            
            }
            else if (SinkTick.Checked == false)
            {
                HaveSinks = 0;  // 0 = No
                NumSinks = 0;   // N/A
            }


            //Sources
            if (SourceTick.Checked == true)
            {
                // Have Source?
                NumSources = Convert.ToInt32(this.NumSourceTB.Text);                    // Number of Sources

                //XYSink
                string XSourceInput = XSourceTB.Text;
                XSourceInput = XSourceInput.Replace("\r\n", " ");
                XSourceInput = XSourceInput.Replace("\t", " ");
                XSourceInput = XSourceInput.Replace(",", " ");
                XSourceInput = Regex.Replace(XSourceInput, @"\s+", " ");
                XSourceInput = XSourceInput.Trim();
                string[] XSourceInput_Split = XSourceInput.Split(' ');
                SourceX = new int[XSourceInput_Split.Length];
                int x;

                for (x = 0; x < XSourceInput_Split.Length; x++)
                {
                    SourceX[x] = Convert.ToInt32(XSourceInput_Split[x]);
                }

                // Column Source?
                if (ColSourceTick.Checked == true)
                {
                    ColumnSources = 1;                                                  // Source spans whole column
                }
                else if (ColSourceTick.Checked == false)
                {
                    ColumnSources = 0;

                    string YSourceInput = YSourceTB.Text;
                    YSourceInput = YSourceInput.Replace("\r\n", " ");
                    YSourceInput = YSourceInput.Replace("\t", " ");
                    YSourceInput = Regex.Replace(YSourceInput, @"\s+", " ");
                    YSourceInput = YSourceInput.Replace(",", " ");
                    YSourceInput = YSourceInput.Trim();
                    string[] YSourceInput_Split = YSourceInput.Split(' ');
                    SourceY = new int[YSourceInput_Split.Length];
                    int y;

                    for (y = 0; y < YSourceInput_Split.Length; y++)
                    {
                        SourceY[y] = Convert.ToInt32(YSourceInput_Split[y]);
                    }
                }
            }
            else if (SourceTick.Checked == false)
            {
                NumSources = 0;   // N/A
            }
            
            
            // Outputs
            SaveFrequency = Convert.ToInt32(this.SaveFreqTB.Text);      // Counter interval to save image
            SaveSpacing = SaveFrequency;                                // space between saved files           
            StopAfter = Convert.ToInt32(this.RunLengthTB.Text);

            // Batch
            if (autorestart == 1)
            {
                savefilename = "Run_" + Restart_count;
            }
            else
            {
                savefilename = this.OutputNameTB.Text;
            }

            // General Arrays
            AllBeach = new int[pbEnd, ymax];                           // Flag indicating of cell is entirely beach
            AllRock = new int[pbEnd, ymax];                            // Flag indicating if cell is entirely rock LMV
            PercentFullSand = new double[pbEnd, ymax];                  // Fractional amount of cell full of sediment LMV
            PercentFullRock = new double[pbEnd, ymax];                  // Fractional amount of a cell full of rock LMV
            AboveWater = new int[pbEnd, ymax];      
            AboveTideOLD = new bool[pbEnd, ymax];                          // Flag indicating if a cell is above the tide mark
            TypeOfRock = new char[pbEnd, ymax];                         // Array to control weathering rates of rock along the beach LMV
            Age = new int[pbEnd, ymax];                                 // Age since cell was deposited
            MaxBeachLength = xmax * ymax; //20 * ymax;
            CellDepth = new double[pbEnd, ymax];

            ShorelineCell = new int[pbEnd, ymax];
            Linear_Shoreline = new int[pbEnd, ymax];


            // CM - Adding elevation volumes
            DepthEffectiveArray = new double[pbEnd, ymax];
            //LocalAngle = new double[pbEnd, ymax];
            LowestX = new int[pbEnd, ymax];
            LowestY = new int[pbEnd, ymax];
            SedimentChange = new double[pbEnd, ymax];
            VolumeChange = new double[pbEnd, ymax]; 

            Elevation = new double[pbEnd, ymax];                                            // Elevation of beach
            WaterDepth0 = new double[pbEnd, ymax];                                          // Water depth from DEM (ref: 0m)
            DepthShelf = new double[pbEnd, ymax];                                            // Depth from '0' to Shelf
            DomainDepthCS = new double[pbEnd, ymax];                                         // Depth to domain bottom from continental shelf
            DepthShelfMaterial = new double[pbEnd, ymax];                                    // Depth of material to shelf from 0 level (will sometimes be same as depthShelf)
            TElevationCS = new double[pbEnd, ymax];                                        // Total elevation of material from continental shelf (used to work out volume!)
            TElevationDomain = new double[pbEnd, ymax];                                     // Total elevation of material from bottom of the domain (used to work out above/below water)
            Volume = new double[pbEnd, ymax];
            OriginalVol = new double[pbEnd, ymax];
            PreviousVolume = new double[pbEnd, ymax]; ; 
            direction = new int[MaxBeachLength];                                            // 1 = Top   2 = Top right  3 = Right  4 = Bottom Right  5 = Bottom  6 = Bottom left  7 = Left  8 = Top Left
            numCells = new int[MaxBeachLength];                                             // How many cells from the coastline do we extend out for the shoreface slope?
            localSFS = new double[MaxBeachLength];
            XSt = new int[MaxBeachLength];;
            YSt =  new int[MaxBeachLength];;

            // Computational Arrays (determined for each time step)
            X = new int[MaxBeachLength];                         
            Y = new int[MaxBeachLength];
            initialX = new int[MaxBeachLength];
            initialY = new int[MaxBeachLength];
            XBehind = new int[MaxBeachLength];                   
            YBehind = new int[MaxBeachLength];                   
            XRock = new int[MaxBeachLength];                     
            YRock = new int[MaxBeachLength];                     
            XRockBehind = new int[MaxBeachLength];               
            YRockBehind = new int[MaxBeachLength];               
            InShadow = new char[MaxBeachLength];
            InShadow_domain = new double[pbEnd, ymax];
            ShorelineAngle = new double[MaxBeachLength];      
            SurroundingAngle = new double[MaxBeachLength];    
            UpWind = new char[MaxBeachLength];                  
            VolumeIn = new double[MaxBeachLength];            
            VolumeOut = new double[MaxBeachLength];           
            VolumeAcrossBorder = new double[MaxBeachLength];
            ActualVolumeAcross = new double[MaxBeachLength];          
            DirectionAcrossBorder = new char[MaxBeachLength];
            FlowThroughCell = new char[MaxBeachLength];        
            DistanceToBeach = new double[MaxBeachLength];     
            MinDistanceToBeach = new double[MaxBeachLength];  
            ClosestBeach = new int[MaxBeachLength];            
            AmountWeathered = new double[MaxBeachLength];
            //LostMaterial = new double[Convert.ToInt32(StopAfter)];
            Angle_1 = new double[MaxBeachLength];



            // This needs to be placed better - the above shouldn't run if InitialiseFile = 'y', but not using this atm
            if (InitialiseFile == 'y')
            {
                //ControlFile();                    // Read in initialisation data to control model
            }
           
            // Save Files
            if (SaveLine == 1)
            {
                SaveLineToFile();
            }
            if (Metadata == 'y')
            {
                MetaFile();                         // Read in initialisation data to control model
            }

        }
        // ...............CEM FUNCTIONS................................................................................................... //

     

        private void CEMmain(Object sender, EventArgs e)
        {

            if (counter == 0)
            {
                ResultsData();
            }
            
            //WetDryThreshold = (CellWidth/2) * Math.Tan // or A.tan?((ShorefaceSlope * CellWidth) * (Math.PI/180)); //This will be the local slope, but only using a threshold of 1m at the moment - erosion/depo not dependnt on slope)

            // ---------------------------------------    PRIMARY PROGRAM LOOP   -------------------------------- //

            int xx;

            int x, y;
            

            // Random Seed - not sure if this is doing anything atm.. leaving it in for now just incase
            if (seed == -999)
            {
                RandZeroToOne();
            }
            else
            {   
                RandZeroToOne();
            }

            if (autorestart == 1 && counter == 0)
            {
                WaveIn = 0;
                if (WaveIn == 0)
                {
                    string UA_Wave_Content = File.ReadAllText("INPUT_FILES/UA_WaveClimate/UA_WC_Run_" + Restart_count + ".txt");
                    UA_Wave_Content = UA_Wave_Content.Replace("\r\n", " ");
                    UA_Wave_Content = UA_Wave_Content.Replace("\t", " ");
                    UA_Wave_Content = Regex.Replace(UA_Wave_Content, @"\s+", " ");
                    UA_Wave_Content = UA_Wave_Content.Replace(",", " ");
                    UA_Wave_Content = UA_Wave_Content.Trim();
                    string[] UA_Wave_Split = UA_Wave_Content.Split(' ');

                    Asym = Convert.ToDouble(UA_Wave_Split[0]);
                    Highness = Convert.ToDouble(UA_Wave_Split[1]);
                    Highness = 1 - Highness;
                }
                else
                { }

            }

            
            // FindWaveAngle Outside loop - loop is duration of current wave climate
            //if (autorestart == 0)
            //{
                WaveAngle = FindWaveAngle();
            //}

            if (Wavedata == 'y')
            {
                WaveOutFile();
            }

            
            //------------------------
            // Main Loop
            //------------------------


            //  Loop for Duration at the current wave sign and wave angle
            for (xx = 0; xx < Duration; xx++)
            {

                for (int yyy = ymax - 1; yyy >= 0; yyy--)
                {
                    for (int xxx = 0; xxx < pbEnd; xxx++)
                    {
                        PreviousVolume[xxx, yyy] = Volume[xxx, yyy];
                        VolumeChange[xxx, yyy] = 0;
                    }
                }


                if (DoTidesTick.Checked == true)
                {
                    // Set the water level
                    WLCount++;

                    if (WLCount > WLArray.Length - 1)
                    {
                        //WaterLevel = WLArray[WLArray.Length - 1];
                        WLCount = 0;
                    }
                    else
                    {
                        WaterLevel = WLArray[WLCount];
                    }
                }
                else
                {
                    WaterLevel = 0;
                }
                if (DoSLRTick.Checked == true)
                {
                    SLRCount++;

                    if (SLRCount > SLRArray.Length - 1)
                    {
                        WaterLevel += SLR;
                    }
                    else
                    {
                        WaterLevel += SLRArray[SLRCount];
                    }
                }

                PeriodicBoundaryCopy();


                ZeroVars();

                //------------------------
                // Find the Beach (w or w/ tides)
                //------------------------


                // Initialize for Find Beach Cells  (make sure strange beach does not cause trouble)
                FellOffArray = 'y';
                FindStart = 1;
                FellOffRockArray = 'y';
                FindRockStart = 0;

                // TIDES
                if (DoTides == 1)
                {
                    FindTideBeach();

                    while (FellOffArray == 'y')
                    {
                        FindTideBeachCells(FindStart);
                        FindStart += FindCellError;

                        if (FindStart > (pbEnd/2))//xDisplayStart + 1)
                        {
                            return;
                        }
                    }
                }
                // NO TIDES   
                else if (DoTides == 0)
                {
                    while (FellOffArray == 'y')
                    {
                        // Look for beach - if you fall off of array, bump over a little and try again
                        FindBeachCells(FindStart);
                        FindStart += FindCellError;

                        //// Get Out if no good beach spots exist - finish program
                        //if (FindStart > (pbEnd / 2))
                        //{
                        //    FindLooseMaterial();
                        //}

                        // Get Out if no good beach spots exist - finish program
                        if (FindStart > (pbEnd/2))//xDisplayStart + 1)
                        {
                            return;
                        }
                    }
                }

                //while (FellOffRockArray == 'y')
                //{
                //    FindRockCells(FindRockStart);
                //    FindRockStart += FindCellError;

                //    if (FindRockStart > xDisplayStart + 1)
                //    {
                //        return;
                //    }
                //}

                //--------------
                // Sediment Transport 
                //--------------

                //if (counter == 0)
                //{
                //    StreamWriter OriginalVol = new StreamWriter("OUTPUT_FILES/MorphChange/OriginalVol.out");
                //    OriginalVol.Write("ncols " + ColumnTB.Text + Environment.NewLine + "nrows " + RowsTB.Text + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);

                //    for (int yyy = ymax - 1; yyy >= 0; yyy--)
                //    {
                //        for (int xxx = 0; xxx < pbEnd; xxx++)
                //        {
                //            OriginalVol.Write(Volume[xxx, yyy] + " ");
                //            TotalVolumeStart += Volume[xxx, yyy];

                //            if (AboveWater[xxx, yyy] == 1)
                //            {
                //                TotalVolAboveStart += Volume[xxx, yyy];
                //            }
                //        }
                //        OriginalVol.Write(Environment.NewLine);
                //    }
                //    OriginalVol.Write(Environment.NewLine + TotalVolumeStart + ", " + TotalVolAboveStart);

                //    OriginalVol.Close();

                //    StreamWriter XY_Start = new StreamWriter("OUTPUT_FILES/MorphChange/XY_Start.out");

                //    for (int Loop = 0; Loop < X.Length; Loop++)
                //    {
                //        XY_Start.Write(X[Loop] + ", " + Y[Loop] + Environment.NewLine);
                //    }
                //    XY_Start.Close();

                //}

                //RockCalculations();

                ShadowSweep();

                DetermineAngles();

                DetermineSedTransport();

                //------------------------
                // Sources/Sinks
                //------------------------
                
                //if (HaveSinks == 1)
                //{
                //    DoSink();
                //    VolumeRecal();
                //}
                //if (NumSources >= 1)
                //{
                //    DoSource();
                //    VolumeRecal();
                //}


                //------------------------
                // More Sediment Transport
                //------------------------

                //CheckOverwashSweep();

                FlowInCell();

                FixFlow();

                FindAverageShoreface();

                TransportSedimentSweep();

                VolumeRecal();

                //RedrawCoastline();

                //FixBeach();

                //OopsImDiffusing();

                OopsImLandsliding();

                //VolumeRecal();

                //PeriodicBoundaryCopy();


                //------------------------
                // Clean Up
                //------------------------

                // Age Empty Cells            
                if ((counter % AgeUpdate == 0) && SaveAge == 1)
                {
                    AgeCells();
                }

                //if (counter == 0)
                //{
                //    SandOutput();
                //}

                // Save File/Image           
                if (counter == 0)
                {
                    SaveImageFunct();
                }

                // Save results data
                if (counter % Resuldata_freq == 0)
                {
                    ResultsData();
                }

                


                if ((counter % SaveFrequency == 0 && counter > StartSavingAt) || (counter == StopAfter)) //|| (counter > 36500 && counter < 44000 && counter % 365 == 0))
                {
                    //if (SaveLine == 1)
                    //{
                    //    SaveLineToFile();
                    //}
                    //if (SaveFile == 1 || SaveFile == 2)
                    //{
                    //    SaveSandToFile();
                    //}

                    if (SaveImage == 1)
                    {
                        SaveImageFunct();
                    }
                }


                //SandOutput();


                if ((counter == 0 || counter % SaveFrequency == 0) && SaveDEM == 1)
                {
                    // Batch
                    StreamWriter TElevationDomain_FILE2;
                    StreamWriter TElevationCS_FILE;
                    StreamWriter TElevationCS_Above;
                    StreamWriter TElevationCS_Below;
                    if (autorestart == 1)
                    {
                        TElevationDomain_FILE2 = new StreamWriter("OUTPUT_FILES/Run_" + Restart_count + "/TElevationDomain_File_" + Restart_count + "_" + counter + ".dat");
                        TElevationCS_FILE = new StreamWriter("OUTPUT_FILES/Run_" + Restart_count + "/TElevationCS_File_" + Restart_count + "_" + counter + ".dat");
                        TElevationCS_Above = new StreamWriter("OUTPUT_FILES/Run_" + Restart_count + "/TElevationCS_Above_" + Restart_count + "_" + counter + ".dat");
                        TElevationCS_Below = new StreamWriter("OUTPUT_FILES/Run_" + Restart_count + "/TElevationCS_Below_" + Restart_count + "_" + counter + ".dat");
                    }
                    else
                    {
                        TElevationDomain_FILE2 = new StreamWriter("OUTPUT_FILES/TElevationDomain_File_" + counter + ".dat");
                        TElevationCS_FILE = new StreamWriter("OUTPUT_FILES/TElevationCS_File_" + counter + ".dat");
                        TElevationCS_Above = new StreamWriter("OUTPUT_FILES/TElevationCS_Above_" + counter + ".dat");
                        TElevationCS_Below = new StreamWriter("OUTPUT_FILES/TElevationCS_Below_" + counter + ".dat");
                    }

                    TElevationDomain_FILE2.Write("ncols " + pbEnd + Environment.NewLine + "nrows " + ymax + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);
                    TElevationCS_FILE.Write("ncols " + pbEnd + Environment.NewLine + "nrows " + ymax + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);
                    TElevationCS_Above.Write("ncols " + pbEnd + Environment.NewLine + "nrows " + ymax + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);
                    TElevationCS_Below.Write("ncols " + pbEnd + Environment.NewLine + "nrows " + ymax + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);

                    int r, s;
                    for (s = ymax - 1; s >= 0; s--)
                    {
                        for (r = 0; r < pbEnd; r++)
                        {
                            TElevationDomain_FILE2.Write(TElevationDomain[r, s] + " ");
                            TElevationCS_FILE.Write(TElevationCS[r, s] + " ");

                            if (AboveWater[r, s] == 1)
                            {
                                TElevationCS_Above.Write(TElevationCS[r, s] + " ");
                                TElevationCS_Below.Write("0 ");
                            }
                            else if (AboveWater[r, s] == 0)
                            {
                                TElevationCS_Above.Write("0 ");
                                TElevationCS_Below.Write(TElevationCS[r, s] + " ");
                            }
                            else
                            {
                                TElevationCS_Above.Write(-9999);
                                TElevationCS_Below.Write(-9999);
                            }
                        }
                        TElevationDomain_FILE2.Write(Environment.NewLine);
                        TElevationCS_FILE.Write(Environment.NewLine);
                        TElevationCS_Above.Write(Environment.NewLine);
                        TElevationCS_Below.Write(Environment.NewLine);
                    }
                    TElevationDomain_FILE2.Close();
                    TElevationCS_FILE.Close();
                    TElevationCS_Above.Close();
                    TElevationCS_Below.Close();
                }

                counter++;
                cycle += time_factor / 60;

                // A day!
                time_factor = 86400;
                
                // Set the iteration number
                this.IterationStatusPanel.Text = "it = " + counter.ToString();

                // Set the time
                if (cycle <= 1440)
                {
                    this.TimeStatusPanel.Text = string.Format("t = {0:F6} min", cycle); // O is the placeholder, F6 is the format (fixed point, 6 decimal digits)
                }
                else
                {
                    this.TimeStatusPanel.Text = string.Format("t = {0:F6} day", cycle / 1440);
                }

                // save data every specified interval. Passes the cycle which becomes the file extension
                if (cycle >= save_time)
                {
                    save_time += saveinterval;
                }

                hit = 0;

                // --------------------------------------- END OF CEM MAIN --------------------------------------------------      


                //------------------------
                // Have we reached the end?
                //------------------------

                if (counter == (StopAfter + 1))
                {
                    // Batch
                    if (autorestart == 1)
                    {
                        if (Restart_count <= maxRuns)
                        {
                            Application.Restart();
                        }
                        else
                        {
                            StreamWriter Restart_count_zero = new StreamWriter("OUTPUT_FILES/Restart_Count_FILE.txt");
                            Restart_count_zero.Write("0");
                            Restart_count_zero.Close();
                        }
                        Application.Exit();
                    }
                    else
                    {
                        endTime = DateTime.Now.TimeOfDay;
                        speed = (endTime - startTime);
                        DialogResult Result = MessageBox.Show(("Program at " + (counter - 1) + " days \nDo you want to exit? \n\nSpeed: " + speed.Hours + ":" + speed.Minutes + ":" + speed.Seconds + "(hh:mm:ss)"), " ", MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button1, MessageBoxOptions.DefaultDesktopOnly);

                        if (Result == DialogResult.Yes)
                        {
                            StreamWriter EndVol = new StreamWriter("OUTPUT_FILES/MorphChange/EndVol" + WaveFileTB.Text + ".out");
                            EndVol.Write("ncols " + ColumnTB.Text + Environment.NewLine + "nrows " + RowsTB.Text + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);

                            for (int yyyy = ymax - 1; yyyy >= 0; yyyy--)
                            {
                                for (int xxxx = 0; xxxx < pbEnd; xxxx++)
                                {
                                    EndVol.Write(Volume[xxxx, yyyy] + " ");
                                    TotalVolumeEnd += Volume[xxxx, yyyy];

                                    if (AboveWater[xxxx, yyyy] == 1)
                                    {
                                        TotalVolAboveEnd += Volume[xxxx, yyyy];
                                    }
                                }
                                EndVol.Write(Environment.NewLine);
                            }
                            EndVol.Write(Environment.NewLine + TotalVolumeEnd + ", " + TotalVolAboveEnd);

                            EndVol.Close();


                            StreamWriter XY_End = new StreamWriter("OUTPUT_FILES/MorphChange/XY_End_" + WaveFileTB.Text + ".out");

                            for (int Loop = 0; Loop < X.Length; Loop++)
                            {
                                XY_End.Write(X[Loop] + ", " + Y[Loop] + Environment.NewLine);
                            }
                            XY_End.Close();

                            Application.Exit();
                        }
                    }
                }
            }
        }



        // Set Up
        void PeriodicBoundaryCopy()
        {
        // Simulates periodic boundary conditions by copying middle section to front and end of arrays

            int x, y;
            
            for (x = xmax; x < xDisplayEnd; x++)
            {
                for (y = 0; y < ymax; y++)
                { 
                    //AllBeach[x - xmax, y] = AllBeach[x, y];
                    AllRock[x - xmax, y] = AllRock[x, y];
                    TypeOfRock[x - xmax, y] = TypeOfRock[x, y];
                    PercentFullSand[x - xmax, y] = PercentFullSand[x, y];
                    PercentFullRock[x - xmax, y] = PercentFullRock[x, y];

                    AboveTideOLD[x - xmax, y] = AboveTideOLD[x, y];
                    AboveWater[x - xmax, y] = AboveWater[x, y];
                    ShorelineCell[x - xmax, y] = ShorelineCell[x, y];
                    Linear_Shoreline[x - xmax, y] = Linear_Shoreline[x, y];
                    
                    Age[x - xmax, y] = Age[x, y];

                    Elevation[x - xmax, y] = Elevation[x, y];
                    Volume[x - xmax, y] = Volume[x, y];
                    PreviousVolume[x - xmax, y] = PreviousVolume[x, y];
                    VolumeChange[x - xmax, y] = VolumeChange[x, y];
                    DepthShelf[x - xmax, y] = DepthShelf[x, y];
                    DepthShelfMaterial[x - xmax, y] = DepthShelfMaterial[x, y];


                    WaterDepth0[x - xmax, y] = WaterDepth0[x, y];
                    DomainDepthCS[x - xmax, y] = DomainDepthCS[x, y];
                    TElevationCS[x - xmax, y] = TElevationCS[x, y];
                    TElevationDomain[x - xmax, y] = TElevationDomain[x, y];
                }
            }

            for (x = xDisplayStart; x < xmax; x++)
            {
                for (y = 0; y < ymax; y++)
                {
                    //AllBeach[x + xmax, y] = AllBeach[x, y];
                    AllRock[x + xmax, y] = AllRock[x, y];
                    TypeOfRock[x + xmax, y] = TypeOfRock[x, y];
                    PercentFullSand[x + xmax, y] = PercentFullSand[x, y];
                    PercentFullRock[x + xmax, y] = PercentFullRock[x, y];

                    AboveTideOLD[x + xmax, y] = AboveTideOLD[x, y];
                    AboveWater[x + xmax, y] = AboveWater[x, y];
                    ShorelineCell[x + xmax, y] = ShorelineCell[x, y];
                    Linear_Shoreline[x + xmax, y] = Linear_Shoreline[x, y];

                    Age[x + xmax, y] = Age[x, y];

                    Elevation[x + xmax, y] = Elevation[x, y];
                    Volume[x + xmax, y] = Volume[x, y];
                    PreviousVolume[x + xmax, y] = PreviousVolume[x, y];
                    VolumeChange[x + xmax, y] = VolumeChange[x, y];
                    DepthShelf[x + xmax, y] = DepthShelf[x, y];
                    DepthShelfMaterial[x + xmax, y] = DepthShelfMaterial[x, y];

                    WaterDepth0[x + xmax, y] = WaterDepth0[x, y];
                    DomainDepthCS[x + xmax, y] = DomainDepthCS[x, y];
                    TElevationCS[x + xmax, y] = TElevationCS[x, y];
                    TElevationDomain[x + xmax, y] = TElevationDomain[x, y];
                }
            }

            
            //for (int i = 0; i < 100; i++)
            //{
            //    Elevation[0, i] = 60;
            //    TElevationCS[0, i] = DepthShelf[0, i] + Elevation[0, i];
            //    TElevationDomain[0, i] = TElevationCS[0, i] + DomainDepthCS[0, i];
            //    Volume[0, i] = TElevationCS[0, i] * CellWidth * CellWidth;
            //    PreviousVolume[0, i] = Volume[0, i];                    
            //    WaterDepth0[0, i] = 0;
            //    AboveWater[0, i] = 1;

            //    Elevation[1, i] = 60;
            //    TElevationCS[1, i] = DepthShelf[1, i] + Elevation[1, i];
            //    TElevationDomain[1, i] = TElevationCS[1, i] + DomainDepthCS[0, i];
            //    Volume[1, i] = TElevationCS[1, i] * CellWidth * CellWidth;
            //    PreviousVolume[0, i] = Volume[0, i];
            //    WaterDepth0[1, i] = 0;
            //    AboveWater[1, i] = 1;
            //}
            

            ////StreamWriter AbovWater = new StreamWriter("OUTPUT_FILES/abovpb.out");
            ////for (y = ymax - 1; y >= 0; y--)
            ////{
            ////    for (x = xDisplayStart; x < xDisplayEnd; x++)
            ////    {
            ////        AbovWater.Write(AboveWater[x, y] + " ");
            ////    }
            ////    AbovWater.Write(Environment.NewLine);
            ////}
            ////AbovWater.Close();

            ////updateGraphics_Click_1(updateGraphicsButton, EventArgs.Empty);
        }
        void AgeCells()
        {
            //// Age Cells

            //int x, y;

            //for (x = 0; x < pbEnd; x++)
            //{
            //    for (y = 0; y < ymax; y++)
            //    {
            //        if (PercentFullSand[x, y] == 0)
            //        {
            //            Age[x, y] = counter % AgeMax;
            //        }
            //    }
            //}
        }



        // Computer-Generated DEM
        void InitConds()
        {
            //counter = 0;

            //if (InitCType == 0)
            //{
            //    InitNormal();
            //}
            //else if (InitCType == 1)
            //{
            //    while (InitWiggly() == -1)
            //    {
            //    }
            //}

            //else if (InitCType == 2)
            //{
            //    initBlock();
            //}

            //if (InitialPert != 0)
            //{
            //    InitPert();
            //}

            //else
            //{
            //    MessageBox.Show("Error InitConds");
            //}
            //return;
        }

        void InitNormal()
        {
            //// Creates initial beach conditions                       
            //// Flat beach with zone of AllBeach = 'y' separated by AllBeach = 'n'         
            //// Block of rock parallel to beach begins at InitRock LMV 
            //// LMV Assume that AllBeach = 'Y' for AllRock cells (and All Full cells)  
            //// Bounding layer set to random fraction of fullness              

            //int x, y, n;
            //int InitialBeach;
            //int InitialRock = 0;
            //int Amp;                // Amplitude of cos curve
            //int blocks = 1;         // Have hard stuff just as blocks near the beach, or columns? 

            //Amp = 10;

            //for (x = 0; x < pbEnd; x++)
            //{
            //    for (y = 0; y < ymax; y++)
            //    {
            //        InitialBeach = InitBeach;
            //        InitialRock = InitRock;

            //        // shoreline is a cosine curve, diffusive LMV
            //        if (DiffusiveHump == 1)
            //        {
            //            InitialRock = Convert.ToInt32((InitRock + (-Amp * Math.Cos((2 * pi * x) / xmax)) - (InitBeach - InitRock - 1)));
            //            InitialBeach = Convert.ToInt32((InitBeach + (-Amp * Math.Cos((2 * pi * x) / xmax))));
            //        }

            //        if (y < InitialRock)
            //        {
            //            PercentFullRock[x, y] = 1.0;
            //            PercentFullSand[x, y] = 0.0;
            //            AllRock[x, y] = 1;
            //            AllBeach[x, y] = 0;
            //        }

            //        else if (y == InitialRock)
            //        {
            //            if (InitialSmoothRock == 1)
            //            {
            //                PercentFullRock[x, y] = 0.20;
            //                PercentFullSand[x, y] = 0.80;
            //            }
            //            else
            //            {
            //                PercentFullRock[x, y] = RandZeroToOne();
            //                PercentFullSand[x, y] = 1 - PercentFullRock[x, y];
            //            }

            //            AllRock[x, y] = 0;
            //            AllBeach[x, y] = 1;
            //        }

            //        else if ((y > InitialRock) && (y < InitialBeach))
            //        {
            //            PercentFullRock[x, y] = 0.0;
            //            PercentFullSand[x, y] = 1.0;
            //            AllRock[x, y] = 0;
            //            AllBeach[x, y] = 0;
            //        }

            //        else if (y == InitialBeach)
            //        {
            //            if (InitialSmooth == 1)
            //            {
            //                PercentFullSand[x, y] = 0.5;
            //            }
            //            else
            //            {
            //                PercentFullSand[x, y] = RandZeroToOne();
            //            }
            //            AllRock[x, y] = 0;
            //            AllBeach[x, y] = 0;
            //        }

            //        else if (y > InitialBeach)
            //        {
            //            PercentFullSand[x, y] = 0;
            //            AllRock[x, y] = 0;
            //            AllBeach[x, y] = 0;
            //        }

            //        Age[x, y] = 0;
            //    }
            //}

            //if (NumberChunk != 0)
            //{
            //    for (y = 0; y <= ymax; y++)  // Assign fast and slow weathering portions
            //    {
            //        for (n = 0; n <= 2 * NumberChunk; n++)
            //        {
            //            for (x = n * ChunkLength; x < ((n + 2) * ChunkLength); x++)
            //            {
            //                if (n % 3 == 0 && (blocks == 0 || x > InitialRock - 3))
            //                // if even 
            //                {
            //                    TypeOfRock[x, y] = 's';
            //                }
            //                else
            //                // if odd
            //                {
            //                    TypeOfRock[x, y] = 'f';
            //                }
            //            }
            //        }
            //    }
            //}
            //else //make everything fast
            //{
            //    for (y = 0; y < ymax; y++)
            //    {
            //        for (x = 0; x < xDisplayEnd; x++)
            //        {
            //            TypeOfRock[x, y] = 'f';
            //        }
            //    }
            //}
        }

        void InitPert()
        {
            //// Andrew's initial bump        

            //int x, y;
            //int PWidth;
            //int PHeight;
            //int PYstart;


            //// Square perturbation
            //if (InitialPert == 1)
            //{
            //    PWidth = (xmax / (xmax / 2));
            //    PHeight = PWidth;
            //    PYstart = 2;

            //    // Fill AllBeach areas
            //    while ((PYstart + PWidth) < pbEnd)
            //    {
            //        for (y = InitBeach; y < InitBeach + PHeight; y++)
            //        {
            //            for (x = PYstart; x < PYstart + PWidth; x++)
            //            {
            //                PercentFullSand[x, y] = 1.0;
            //                AllBeach[x, y] = 1;
            //            }
            //        }

            //        //// PercentFull Top
            //        //for (x = PYstart - 1; x <= PYstart + PWidth + 1; x++)
            //        //{
            //        //    PercentFullSand[x, InitBeach + PHeight + 1] = RandZeroToOne();
            //        //}

            //        //// PercentFull Sides
            //        //for (y = InitBeach; y <= InitBeach + PHeight; y++)
            //        //{
            //        //    PercentFullSand[PYstart - 1, y] = RandZeroToOne();
            //        //    PercentFullSand[PYstart + PWidth + 1, y] = RandZeroToOne();
            //        //} 

            //        PYstart = PYstart + (PWidth * 3);
            //    }
            //}

            //// Another Perturbation  - steep point
            //else if (InitialPert == 2)
            //{
            //    y = InitBeach;

            //    PercentFullSand[17, y] = 0.8;
            //    PercentFullSand[18, y] = 1.0;
            //    AllBeach[18, y] = 1;
            //    PercentFullSand[19, y] = 0.8;

            //    y = InitBeach + 1;

            //    PercentFullSand[17, y] = 0.6;
            //    PercentFullSand[18, y] = 1.0;
            //    AllBeach[18, y] = 1;
            //    PercentFullSand[19, y] = 0.6;

            //    y = InitBeach + 2;

            //    PercentFullSand[17, y] = 0.2;
            //    PercentFullSand[18, y] = 1.0;
            //    AllBeach[18, y] = 1;
            //    PercentFullSand[19, y] = 0.2;

            //    y = InitBeach + 3;

            //    PercentFullSand[18, y] = 0.3;
            //}

            //// Square perturbation
            //else if (InitialPert == 3)
            //{
            //    PWidth = xmax / (xmax / 10);
            //    PHeight = PWidth / 2;
            //    PYstart = xmax - (PWidth / 2);

            //    for (y = InitBeach; y < InitBeach + PHeight; y++)
            //    {
            //        for (x = PYstart; x < PYstart + PWidth; x++)
            //        {
            //            PercentFullSand[x, y] = 1.0;
            //            AllBeach[x, y] = 1;
            //        }
            //    }

            //    //// PercentFull Top
            //    //for (x = PYstart - 1; x <= PYstart + PWidth + 1; x++)
            //    //{
            //    //    PercentFullSand[x, InitBeach + PHeight + 1] = RandZeroToOne();
            //    //}

            //    //// PercentFull Sides
            //    //for (y = InitBeach; y <= InitBeach + PHeight; y++)
            //    //{
            //    //    PercentFullSand[PYstart - 1, y] = RandZeroToOne();
            //    //    PercentFullSand[PYstart + PWidth + 1, y] = RandZeroToOne();
            //    //} 
            //}
        }

        //CM: Comp-generated, but having issues getting these to work using InitPert instead at the moment
        int InitWiggly()
        {
            //int x, y, curve;
            //int NumCurves = 4;
            //double[] RockLine = new double[pbEnd];
            //int curveFactor = 3;                            // decrease fundamental wavelength/increase frequency (by a factor) -- make it 1 for wavelength = xmax
            //double Amp, AmpMax = InitRock / 6.0;            // maximum amplitude of the component sin waves
            //int Min = Convert.ToInt32(0.10 * ymax);
            //int Max = Convert.ToInt32(0.95 * ymax);         // determines acceptable max amplitude of resulting curve
            //double[] BeachLine = new double[pbEnd];

            //for (x = 0; x < pbEnd; x++)
            //{
            //    RockLine[x] = InitRock;
            //}


            //for (curve = 1; curve <= NumCurves; curve++)
            //{
            //    Amp = RandZeroToOne() * AmpMax;

            //    for (x = 1; x < pbEnd; x++)
            //    {
            //        RockLine[x] = Math.Ceiling(RockLine[x] + (Amp * Math.Sin(x * (curve * curveFactor) * 2.0 * pi / xmax)));
            //        BeachLine[x] = RockLine[x] + 1;

            //        if (RockLine[x] < Min || RockLine[x] > Max)
            //        {
            //            return -1;
            //        }
            //    }
            //}

            //for (y = 0; y < ymax; y++)
            //{
            //    for (x = 0; x < pbEnd; x++)
            //    //{
            //    //    if (y < RockLine[x])
            //    //    {
            //    //        PercentFullRock[x, y] = 1.0;
            //    //        PercentFullSand[x, y] = 0.0;
            //    //        AllRock[x, y] = 'y';
            //    //        TypeOfRock[x, y] = 's';
            //    //        AllBeach[x, y] = 'y';
            //    //    }
            //    //    else if (y == RockLine[x])
            //    //    {
            //    //        PercentFullRock[x, y] = 0.5;
            //    //        PercentFullSand[x, y] = 0.5;
            //    //        AllRock[x, y] = 'n';
            //    //        AllBeach[x, y] = 'n';
            //    //    }
            //    //    else
            //    //    {
            //    //        PercentFullRock[x, y] = 0.0;
            //    //        PercentFullSand[x, y] = 0.0;
            //    //        AllRock[x, y] = 'n';
            //    //        AllBeach[x, y] = 'n';
            //    //    }

            //    //    if (y == BeachLine[x])
            //    //    {
            //    //        PercentFullSand[x, y] = 1.0;
            //    //    }

            //    //    Age[x, y] = 0;
            //    //}
            //    //}
            //    {
            //        TypeOfRock[x, y] = 's';

            //        if (y < RockLine[x])
            //        {
            //            PercentFullRock[x, y] = 1.0;
            //            PercentFullSand[x, y] = 0.0;
            //            AllRock[x, y] = 1;
            //            AllBeach[x, y] = 1;
            //        }
            //        else if (y == RockLine[x])
            //        {
            //            PercentFullRock[x, y] = 0.0;
            //            PercentFullSand[x, y] = 0.5;
            //            AllRock[x, y] = 0;
            //            AllBeach[x, y] = 0;
            //        }
            //        else
            //        {
            //            PercentFullRock[x, y] = 0.0;
            //            PercentFullSand[x, y] = 0.0;
            //            AllRock[x, y] = 0;
            //            AllBeach[x, y] = 0;
            //        }
            //        Age[x, y] = 0;
            //    }
            //}
            return 0;
        }

        int initBlock()
        {
            //int x, y, n;
            //int blockHeight = 4;
            //int NumBlocks = 2;      // makes NumBlocks evenly spaced blocks
            //int blockWidth = (xmax / (NumBlocks * 2));

            //for (y = 0; y < ymax; y++)
            //{
            //    for (x = 0; x < pbEnd; x++)
            //    {
            //        TypeOfRock[x, y] = 'f';
            //        if (y < InitRock)
            //        {
            //            PercentFullRock[x, y] = 1.0;
            //            PercentFullSand[x, y] = 0.0;
            //            AllRock[x, y] = 1;
            //            AllBeach[x, y] = 1;
            //        }
            //        else if (y < InitBeach)
            //        {
            //            PercentFullRock[x, y] = 0.0;
            //            PercentFullSand[x, y] = 1.0;
            //            AllRock[x, y] = 0;
            //            AllBeach[x, y] = 1;
            //        }
            //        else if (y == InitBeach)
            //        {
            //            PercentFullRock[x, y] = 0.0;
            //            PercentFullSand[x, y] = RandZeroToOne();
            //            AllRock[x, y] = 0;
            //            AllBeach[x, y] = 0;
            //        }
            //        else
            //        {
            //            PercentFullRock[x, y] = 0.0;
            //            PercentFullSand[x, y] = 0.0;
            //            AllRock[x, y] = 0;
            //            AllBeach[x, y] = 0;
            //        }
            //        Age[x, y] = 0;
            //    }
            //}
            //// the regularly-spaced blocks
            //for (n = 1; n <= NumBlocks; n++)
            //{
            //    for (y = InitRock; y >= InitRock - blockHeight; y--)
            //    {
            //        // block starts @ upper left corner
            //        for (x = xDisplayStart + n * xmax / (NumBlocks + 1); x < xDisplayStart + n * xmax / (NumBlocks + 1) + blockWidth && x < pbEnd; x++)
            //        {
            //            PercentFullRock[x, y] = 1.0;
            //            PercentFullSand[x, y] = 0.0;
            //            AllRock[x, y] = 1;
            //            TypeOfRock[x, y] = 's';
            //            AllBeach[x, y] = 1;
            //        }
            //    }
            //}
            //// now here's space for ad hoc blocks
            //// ad hoc block 1
            //for (y = InitRock; y >= InitRock - blockHeight; y--)
            //{
            //    for (x = xDisplayStart; x < xDisplayStart + 10; x++)
            //    {
            //        PercentFullRock[x, y] = 1.0;
            //        PercentFullSand[x, y] = 0.0;
            //        AllRock[x, y] = 1;
            //        TypeOfRock[x, y] = 's';
            //        AllBeach[x, y] = 1;
            //    }
            //}
            //// ad hoc block 2 
            //for (y = InitRock; y >= InitRock - blockHeight; y--)
            //{
            //    for (x = xDisplayEnd - 90; x < xDisplayEnd; x++)
            //    {
            //        PercentFullRock[x, y] = 1.0;
            //        PercentFullSand[x, y] = 0.0;
            //        AllRock[x, y] = 1;
            //        TypeOfRock[x, y] = 's';
            //        AllBeach[x, y] = 1;
            //    }
            //}
            return 0;
        }



        // Get Wave Climate
        double FindWaveAngle()
        {
            // calculates wave angle for given time step

            double Angle = 0.0;

            double RandBin;         // Random number to pick wave angle bin
            double RandAngle;       // Random number to pick wave angle within the bin
            int flag = 1;
            int i = 0;


            if (WaveIn == 0)
            {
                // Method using wave probability step function                          
                //      variable Asym will determine fractional distribution of waves coming from the       
                //      positive direction (positive direction coming from left)  -i.e. fractional wave asymmetry 
                //  Note: Highness actually means lowness, for some reason 

                Angle = RandZeroToOne() * pi / 4.0;

                if (RandZeroToOne() >= Highness)
                {
                    Angle += pi / 4.0;                      // make high angle
                }

                if (RandZeroToOne() >= Asym)
                {
                    Angle = -1.0 * Angle;
                }
            }

            // Method using input binned wave distribution - variables: WaveProb[], WaveMax[], previously input from file using ReadWaveIn()
            if (WaveIn == 1)
            {
                RandBin = RandZeroToOne();
                RandAngle = RandZeroToOne();

                while (flag == 1)
                {
                    i++;

                    if (RandBin < WaveProb[i])
                    {
                        flag = 0;
                    }
                }

                Angle = -(RandAngle * (WaveMax[i] - WaveMax[i - 1]) + WaveMax[i - 1]) * pi / 180;
            }

            if (WaveIn == 2)
            {
                RealWaveIn();                                   // Read real data (angle/period/height)

                Angle = WaveAngleIn + coastrotation;              // Align waveclimate to coastline in CEM

                //if (Angle >= 180.0)
                //{
                //    Angle -= 360.0;                             // Conversion to CEM angles (-180 -- 0 -- +180)
                //}

                ////Angle *= -1;                                      // -1 is there as wave angle is from 90 in the west to -90 in the east

                //Period = WavePeriodIn * waveperiodchange;
                //OffShoreWvHt = WaveHeightIn * waveheightchange;

                //if ((Angle > 90) || (Angle < -90))
                //{
                //    Angle = 0;                                  // if waves were to come from behind coast*/
                //    OffShoreWvHt = 1e-10;                       // if waves were to come from behind coast set to inf small
                //}

                //ADDED
                Period = WavePeriodIn;
                OffShoreWvHt = WaveHeightIn;

                Angle /= radtodeg;
            }

            if (WaveIn == 3)
            {
                WaveAngleIn = Convert.ToDouble(this.WAngleTB.Text);
                WavePeriodIn = Convert.ToDouble(this.WPeriodTB.Text);
                WaveHeightIn = Convert.ToDouble(this.WHeightTB.Text);

                Angle = WaveAngleIn + coastrotation;                        // Align waveclimate to coastline in CEM

                if (Angle >= 180.0)
                {
                    Angle -= 360.0;                                         // Conversion to CEM angles (-180 -- 0 -- +180)
                }

                //Angle *= -1;                                              // -1 is there as wave angle is from 90 in the west to -90 in the east

                Period = WavePeriodIn * waveperiodchange;
                OffShoreWvHt = WaveHeightIn * waveheightchange;

                if ((Angle > 90) || (Angle < -90))
                {
                    Angle = 0;                                              // if waves were to come from behind coast*/
                    OffShoreWvHt = 1e-10;                                   // if waves were to come from behind coast set to inf small
                }

                Angle /= radtodeg;

            }
            return Angle;
        }

        void RealWaveIn()
        {
            // Input real wave data from file
            // Batch
            if (autorestart == 1)
            {
                readwavename = "INPUT_FILES/WaveClimate/WaveClimate_" + Restart_count + ".dat";
                this.WaveFileTB.Text = "WaveClimate_" + Restart_count;
            }
            else
            {
                readwavename = "INPUT_FILES/WaveClimate/" + this.WaveFileTB.Text;
            }

            //WaveAngleIn = 67.5;           
            //WavePeriodIn = 6.65;
            //WaveHeightIn = 1.85;          

            if (counter == 0)
            {
                StreamReader ReadWaveFile = new StreamReader(readwavename);

                realWave_Content = File.ReadAllText(readwavename);
                realWave_Content = realWave_Content.Replace("\r\n", " ");
                realWave_Content = realWave_Content.Replace("\t", " ");
                realWave_Content = Regex.Replace(realWave_Content, @"\s+", " ");
                realWave_Content = realWave_Content.Trim();
                realWave_Split = realWave_Content.Split(' ');

                ReadWaveFile.Close();

                Wavecount = 0;
            }

            if (Wavecount == realWave_Split.Length)
            {
                Wavecount = 0;
            }

            WaveAngleIn = Convert.ToDouble(realWave_Split[Wavecount]);
            Wavecount++;
            WavePeriodIn = Convert.ToDouble(realWave_Split[Wavecount]);
            Wavecount++;
            WaveHeightIn = Convert.ToDouble(realWave_Split[Wavecount]);
            Wavecount++;
        }

        void ReadWaveIn()
        {
        //    ////// HAVE NOT YET CONVERTED!!!!!!!!!!!!!!!!!!!!!!!!!
        //    ////    /*

        //    ////    // Input Wave Distribution

        //    ////    int i;

        //    ////    StreamReader ReadWaveFile = new StreamReader(readwavename);

        //    ////    for (i = 0; i <= 36; i++)
        //    ////    {
        //    ////        WaveMax[i] = 0;
        //    ////        WaveProb[i] = 0;
        //    ////    }


        //    ////    NumWaveBins = ReadWaveFile.Read();

        //    ////    fscanf(ReadWaveFile, " %d \n", &NumWaveBins);

        //    ////        printf("Wave Bins %d \n",NumWaveBins);

        //    ////    WaveMax[0] = -90;
        //    ////    WaveProb[0] = 0;

        //    ////    for (i=1 ; i<= NumWaveBins ; i++)
        //    ////    {
        //    ////        fscanf(ReadWaveFile, " %f %f", &WaveMax[i] , &WaveProb[i]);
        //    ////        printf("i= %d  Wave= %f Prob= %f \n",i, WaveMax[i], WaveProb[i]);
        //    ////    }

        //    ////    fclose(ReadWaveFile);
        //    ////    printf("wave file read! \n");

        //    ////    */
        }



        // Beach Misc
        double MassCount()
        {
            //// Counts the total volume occupied by beach cells
            //// Uses same algorhythm as AdjustShore        
            //// returns a float of the total sum   
            //// Uses AllBeach[][] and PercentFullSand[][]
            //// and InitialDepth, CellWidth, ShelfSlope

            //int x, y;
            //double DepthMC;           // Depth of current cell
            double Mass = 0.0;

            //for (y = 0; y < ymax; y++)
            //{
            //    DepthMC = InitialDepth + ((y - InitBeach) * CellWidth * ShelfSlope);

            //    for (x = 0; x < pbEnd; x++)
            //    {
            //        Mass += PercentFullSand[x, y] * DepthMC;
            //    }
            //}

            return Mass;
        }

 

        // Find shoreline cells - with tides
        void FindTideBeach()
        {
            int x, y, i;

            // Don't need this beacuse only the shorelne ones will change
            for (y = 0; y < ymax; y++)
            {
                for (x = 0; x < pbEnd; x++)
                {
                    if (TElevationDomain[x, y] >= WaterLevel + maxDomainDepth + WDThreshold)
                    {
                        AboveWater[x, y] = 1;
                    }
                    else
                    {
                        AboveWater[x, y] = 0;
                    }
                }
            }
        }

        void FindTideBeachCells(int Xstart)
        {
            // Determines locations of beach cells moving from left to right direction
            // This function will affect and determine the global arrays:  X[] and Y[]
            // This function calls FindNextCell
            // This will define TotalBeachCells for this time step


            
            int x = Xstart;
            int ystart = ymax - 1;
            int z = 1;


            // Finding the start position of the tide beach
            //while (AboveTideOLD[x, ystart] == false)
            while (AboveWater[x, ystart] == 0)
            {
                ystart -= 1;
            }

            //ystart += 1;

            X[0] = Xstart;
            Y[0] = ystart + 1;

            //Need to give these some values for 'weathered rock'
            XBehind[0] = X[0];
            YBehind[0] = Y[0];


            ystart = ymax - 1;
            //while (AboveTideOLD[x + 1, ystart] == false)
            while (AboveWater[x + 1, ystart] == 0)
            {
                ystart -= 1;
            }

            //ystart += 1;

            X[1] = Xstart + 1;
            Y[1] = ystart + 1;

            XBehind[1] = X[0];
            YBehind[1] = Y[0];

            while ((X[z] < pbEnd - 1) && (z < MaxBeachLength - 1))
            {
                z++;

                NextX = -2;
                NextY = -2;
                BehindX = -2;
                BehindY = -2;

                FindNextTideCell(X[z - 1], Y[z - 1], z - 1);
                X[z] = NextX;
                Y[z] = NextY;
                XBehind[z] = BehindX;
                YBehind[z] = BehindY;


                //Print to file X[] and Y[] Arrays
                //XYFile.Write(counter + " " + z + " " + X[z] + " " + Y[z] + Environment.NewLine);

                // If return to start point or go off left side of array, going the wrong direction
                // Jump off and start again closer to middle
                if ((NextX < 1) || ((NextX == X[0]) && (NextY == Y[0])) || (z > MaxBeachLength - 2))
                {
                    FellOffArray = 'y';
                    ZeroVars();
                    return;
                }
            }
            TotalBeachCells = z;
            FellOffArray = 'n';

            if(counter == 0)
            {
                Array.Copy(X, initialX, X.Length);
                Array.Copy(Y, initialY, Y.Length);
            }

            Array.Clear(ShorelineCell, 0, ShorelineCell.Length);

            for (int ii = 0; ii < TotalBeachCells; ii++)
            {
                ShorelineCell[X[ii], Y[ii]] = 1;
            }

            //XYFile.Close();
        }
    
        //void FindNextTideCell(int x, int y, int z)
        //{
        //    // Function to find next cell that is beach moving in the general positive X direction
        //    // changes global variables NextX and NextY, coordinates for the next beach cell
        //    // This function will use but not affect the global arrays:  AllBeach [][], X[], and Y[]

        //    // Came from left
        //    if ((Y[z - 1] == Y[z]) && (X[z - 1] == X[z] - 1))
        //    {
        //        // Top
        //        if (AboveTideOLD[x, y + 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Right
        //        else if (AboveTideOLD[x + 1, y + 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if (AboveTideOLD[x + 1, y] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Right
        //        else if (AboveTideOLD[x + 1, y - 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom
        //        else if (AboveTideOLD[x, y - 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Left
        //        else if (AboveTideOLD[x - 1, y - 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if (AboveTideOLD[x - 1, y] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //    }


        //    // Came from top left                
        //    else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z] - 1))
        //    {
        //        // Top Right
        //        if (AboveTideOLD[x + 1, y + 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if (AboveTideOLD[x + 1, y] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Right
        //        else if (AboveTideOLD[x + 1, y - 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom
        //        else if (AboveTideOLD[x, y - 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Left
        //        else if (AboveTideOLD[x - 1, y - 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if (AboveTideOLD[x - 1, y] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Left
        //        else if (AboveTideOLD[x - 1, y + 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //    }


        //    // Came from above
        //    else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z]))
        //    {
        //        // Right
        //        if (AboveTideOLD[x + 1, y] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Right
        //        else if (AboveTideOLD[x + 1, y - 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom
        //        else if (AboveTideOLD[x, y - 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Left
        //        else if (AboveTideOLD[x - 1, y - 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if (AboveTideOLD[x - 1, y] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top left
        //        else if (AboveTideOLD[x - 1, y + 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Above
        //        else if (AboveTideOLD[x, y + 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //    }


        //    // Came from upper right
        //    else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z] + 1))
        //    {
        //        // Bottom Right
        //        if (AboveTideOLD[x + 1, y - 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom
        //        else if (AboveTideOLD[x, y - 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom left
        //        else if (AboveTideOLD[x - 1, y - 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if (AboveTideOLD[x - 1, y] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Left
        //        else if (AboveTideOLD[x - 1, y + 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top
        //        else if (AboveTideOLD[x, y + 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Upper Right
        //        else if (AboveTideOLD[x + 1, y + 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //    }

        //    // Came from right                
        //    else if ((Y[z - 1] == Y[z]) && (X[z - 1] == X[z] + 1))
        //    {
        //        // Bottom
        //        if (AboveTideOLD[x, y - 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom left
        //        else if (AboveTideOLD[x - 1, y - 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if (AboveTideOLD[x - 1, y] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Left
        //        else if (AboveTideOLD[x - 1, y + 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top
        //        else if (AboveTideOLD[x, y + 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Right
        //        else if (AboveTideOLD[x + 1, y + 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if (AboveTideOLD[x + 1, y] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //    }

        //    // Came from lower right
        //    else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z] + 1))
        //    {
        //        // Bottom left
        //        if (AboveTideOLD[x - 1, y - 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if (AboveTideOLD[x - 1, y] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Left
        //        else if (AboveTideOLD[x - 1, y + 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top
        //        else if (AboveTideOLD[x, y + 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Right
        //        else if (AboveTideOLD[x + 1, y + 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if (AboveTideOLD[x + 1, y] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }


        //        else if (AboveTideOLD[x + 2, y] == true
        //            || AboveTideOLD[x + 2, y - 1] == true
        //            || AboveTideOLD[x + 2, y + 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // LowerRight
        //        else if (AboveTideOLD[x + 1, y - 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }


        //    }
        //    // Came from below 
        //    else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z]))
        //    {
        //        // Left
        //        if (AboveTideOLD[x - 1, y] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top left
        //        else if (AboveTideOLD[x - 1, y + 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top
        //        else if (AboveTideOLD[x, y + 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Right
        //        else if (AboveTideOLD[x + 1, y + 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if (AboveTideOLD[x + 1, y] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Right
        //        else if (AboveTideOLD[x + 1, y - 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Below
        //        else if (AboveTideOLD[x, y - 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //    }

        //    // Came from bottom left
        //    else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z] - 1))
        //    {
        //        // Top Left
        //        if (AboveTideOLD[x - 1, y + 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top
        //        else if (AboveTideOLD[x, y + 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Right
        //        else if (AboveTideOLD[x + 1, y + 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if (AboveTideOLD[x + 1, y] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Right
        //        else if (AboveTideOLD[x + 1, y - 1] == true)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom
        //        else if (AboveTideOLD[x, y - 1] == true)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Left
        //        else if (AboveTideOLD[x - 1, y - 1] == true)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //    }
        //}
        
        void FindNextTideCell(int x, int y, int z)
        {
            // Function to find next cell that is beach moving in the general positive X direction
            // changes global variables NextX and NextY, coordinates for the next beach cell
            // This function will use but not affect the global arrays:  AllBeach [][], X[], and Y[]

            int a = 1;          // if can't find where we came from, look + cell out again
            int b = 1;          // if we can't find the next cell, look another cell out

            //int getOut_a = 0;

            //while (getOut_a == 0 && Y[z - a] > 0 && X[z - a] > 0)
            //{
            // Came from left
            if ((Y[z - a] == Y[z]) && (X[z - a] == X[z] - a))
            {
                int getOut = 0;

                while (getOut == 0)
                {
                    // Top
                    if (AboveWater[x, y + b] == 1)
                    {
                        NextX = x;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Right
                    else if (AboveWater[x + b, y + b] == 1)
                    {
                        NextX = x + b;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Right
                    else if (AboveWater[x + b, y] == 1)
                    {
                        NextX = x + b;
                        NextY = y;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom Right
                    else if (AboveWater[x + b, y - b] == 1)
                    {
                        NextX = x + b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom
                    else if (AboveWater[x, y - b] == 1)
                    {
                        NextX = x;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom Left
                    else if (AboveWater[x - b, y - b] == 1)
                    {
                        NextX = x - b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Left
                    else if (AboveWater[x - b, y] == 1)
                    {
                        NextX = x - b;
                        NextY = y;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    else
                    {
                        b++;
                        getOut = 0;
                    }
                }
            }


            // Came from top left                
            else if ((Y[z - a] == Y[z] + a) && (X[z - a] == X[z] - a))
            {
                int getOut = 0;

                while (getOut == 0)
                {
                    // Top Right
                    if (AboveWater[x + b, y + b] == 1)
                    {
                        NextX = x + b;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Right
                    else if (AboveWater[x + b, y] == 1)
                    {
                        NextX = x + b;
                        NextY = y;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom Right
                    else if (AboveWater[x + b, y - b] == 1)
                    {
                        NextX = x + b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom
                    else if (AboveWater[x, y - b] == 1)
                    {
                        NextX = x;
                        NextY = y - b;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom Left
                    else if (AboveWater[x - b, y - b] == 1)
                    {
                        NextX = x - b;
                        NextY = y - b;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Left
                    else if (AboveWater[x - b, y] == 1)
                    {
                        NextX = x - b;
                        NextY = y;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Left
                    else if (AboveWater[x - b, y + b] == 1)
                    {
                        NextX = x - b;
                        NextY = y + b;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    else
                    {
                        b++;
                        getOut = 0;
                    }
                }
            }


            // Came from above
            else if ((Y[z - a] == Y[z] + a) && (X[z - a] == X[z]))
            {
                int getOut = 0;

                while (getOut == 0)
                {
                    // Right
                    if (AboveWater[x + b, y] == 1)
                    {
                        NextX = x + b;
                        NextY = y;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom Right
                    else if (AboveWater[x + b, y - b] == 1)
                    {
                        NextX = x + b;
                        NextY = y - b;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom
                    else if (AboveWater[x, y - b] == 1)
                    {
                        NextX = x;
                        NextY = y - b;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom Left
                    else if (AboveWater[x - b, y - b] == 1)
                    {
                        NextX = x - b;
                        NextY = y - b;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Left
                    else if (AboveWater[x - b, y] == 1)
                    {
                        NextX = x - b;
                        NextY = y;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top left
                    else if (AboveWater[x - b, y + b] == 1)
                    {
                        NextX = x - b;
                        NextY = y + b;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Above
                    else if (AboveWater[x, y + b] == 1)
                    {
                        NextX = x;
                        NextY = y + b;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    else
                    {
                        b++;
                        getOut = 0;
                    }
                }
            }


            // Came from upper right
            else if ((Y[z - a] == Y[z] + a) && (X[z - a] == X[z] + a))
            {
                int getOut = 0;

                while (getOut == 0)
                {
                    // Bottom Right
                    if (AboveWater[x + b, y - b] == 1)
                    {
                        NextX = x + b;
                        NextY = y - b;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom
                    else if (AboveWater[x, y - b] == 1)
                    {
                        NextX = x;
                        NextY = y - b;
                        BehindX = NextX - b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom left
                    else if (AboveWater[x - b, y - b] == 1)
                    {
                        NextX = x - b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Left
                    else if (AboveWater[x - b, y] == 1)
                    {
                        NextX = x - b;
                        NextY = y;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Left
                    else if (AboveWater[x - b, y + b] == 1)
                    {
                        NextX = x - b;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top
                    else if (AboveWater[x, y + b] == 1)
                    {
                        NextX = x;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Upper Right
                    else if (AboveWater[x + b, y + b] == 1)
                    {
                        NextX = x + b;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    else
                    {
                        b++;
                        getOut = 0;
                    }
                }
            }

            // Came from right                
            else if ((Y[z - a] == Y[z]) && (X[z - a] == X[z] + a))
            {
                int getOut = 0;

                while (getOut == 0)
                {
                    // Bottom
                    if (AboveWater[x, y - b] == 1)
                    {
                        NextX = x;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom left
                    else if (AboveWater[x - b, y - b] == 1)
                    {
                        NextX = x - b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Left
                    else if (AboveWater[x - b, y] == 1)
                    {
                        NextX = x - b;
                        NextY = y;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Left
                    else if (AboveWater[x - b, y + b] == 1)
                    {
                        NextX = x - b;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top
                    else if (AboveWater[x, y + b] == 1)
                    {
                        NextX = x;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Right
                    else if (AboveWater[x + b, y + b] == 1)
                    {
                        NextX = x + b;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Right
                    else if (AboveWater[x + b, y] == 1)
                    {
                        NextX = x + b;
                        NextY = y;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        return;
                    }
                    else
                    {
                        b++;
                        getOut = 0;
                    }
                }
            }

            // Came from lower right
            else if ((Y[z - a] == Y[z] - a) && (X[z - a] == X[z] + a))
            {
                int getOut = 0;

                while (getOut == 0)
                {
                    // Bottom left
                    if (AboveWater[x - b, y - b] == 1)
                    {
                        NextX = x - b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Left
                    else if (AboveWater[x - b, y] == 1)
                    {
                        NextX = x - b;
                        NextY = y;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Left
                    else if (AboveWater[x - b, y + b] == 1)
                    {
                        NextX = x - b;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top
                    else if (AboveWater[x, y + b] == 1)
                    {
                        NextX = x;
                        NextY = y + b;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Right
                    else if (AboveWater[x + b, y + b] == 1)
                    {
                        NextX = x + b;
                        NextY = y + b;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Right
                    else if (AboveWater[x + b, y] == 1)
                    {
                        NextX = x + b;
                        NextY = y;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }

                    // LowerRight
                    else if (AboveWater[x + b, y - b] == 1)
                    {
                        NextX = x + b;
                        NextY = y - b;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }

                    //else if (AboveWater[x + 2, y] == 1
                    //    || AboveWater[x + 2, y - 1] == 1
                    //    || AboveWater[x + 2, y + 1] == 1)
                    //{
                    //    NextX = x + 1;
                    //    NextY = y;
                    //    BehindX = NextX + 1;
                    //    BehindY = NextY;
                    //    //BehindX = x;
                    //    //BehindY = y;
                    //    return;
                    //}

                    else
                    {
                        b++;
                        getOut = 0;
                    }
                }
            }
            // Came from below 
            else if ((Y[z - a] == Y[z] - a) && (X[z - a] == X[z]))
            {
                int getOut = 0;

                while (getOut == 0)
                {
                    // Left
                    if (AboveWater[x - b, y] == 1)
                    {
                        NextX = x - b;
                        NextY = y;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top left
                    else if (AboveWater[x - b, y + b] == 1)
                    {
                        NextX = x - b;
                        NextY = y + b;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top
                    else if (AboveWater[x, y + b] == 1)
                    {
                        NextX = x;
                        NextY = y + b;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Right
                    else if (AboveWater[x + b, y + b] == 1)
                    {
                        NextX = x + b;
                        NextY = y + b;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Right
                    else if (AboveWater[x + b, y] == 1)
                    {
                        NextX = x + b;
                        NextY = y;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom Right
                    else if (AboveWater[x + b, y - b] == 1)
                    {
                        NextX = x + b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Below
                    else if (AboveWater[x, y - b] == 1)
                    {
                        NextX = x;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    else
                    {
                        b++;
                        getOut = 0;
                    }
                }
            }

            // Came from bottom left
            else if ((Y[z - a] == Y[z] - a) && (X[z - a] == X[z] - a))
            {
                int getOut = 0;

                while (getOut == 0)
                {
                    // Top Left
                    if (AboveWater[x - b, y + b] == 1)
                    {
                        NextX = x - b;
                        NextY = y + b;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top
                    else if (AboveWater[x, y + b] == 1)
                    {
                        NextX = x;
                        NextY = y + b;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Right
                    else if (AboveWater[x + b, y + b] == 1)
                    {
                        NextX = x + b;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Right
                    else if (AboveWater[x + b, y] == 1)
                    {
                        NextX = x + b;
                        NextY = y;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom Right
                    else if (AboveWater[x + b, y - b] == 1)
                    {
                        NextX = x + b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom
                    else if (AboveWater[x, y - b] == 1)
                    {
                        NextX = x;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom Left
                    else if (AboveWater[x - b, y - b] == 1)
                    {
                        NextX = x - b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    else
                    {
                        b++;
                        getOut = 0;
                    }
                }
                //}
                //else
                //{
                //    a++;
                //    getOut_a = 0;
                //}
            }
            else if (X[z - a] < X[z])
            {
                int getOut = 0;

                while (getOut == 0 && (x + b < pbEnd - 1))
                {
                    // Top
                    if (AboveWater[x, y + b] == 1)
                    {
                        NextX = x;
                        NextY = y + b;
                        BehindX = NextX + b;
                        BehindY = NextY;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Right
                    else if (AboveWater[x + b, y + b] == 1)
                    {
                        NextX = x + b;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Right
                    else if (AboveWater[x + b, y] == 1)
                    {
                        NextX = x + b;
                        NextY = y;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom Right
                    else if (AboveWater[x + b, y - b] == 1)
                    {
                        NextX = x + b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY - b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    else
                    {
                        b++;
                        getOut = 0;
                    }
                }
            }
            else if (X[z - a] > X[z])
            {
                int getOut = 0;

                while (getOut == 0 && (x - b > 0))
                {
                    // Bottom
                    if (AboveWater[x, y - b] == 1)
                    {
                        NextX = x;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Bottom left
                    else if (AboveWater[x - b, y - b] == 1)
                    {
                        NextX = x - b;
                        NextY = y - b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Left
                    else if (AboveWater[x - b, y] == 1)
                    {
                        NextX = x - b;
                        NextY = y;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    // Top Left
                    else if (AboveWater[x - b, y + b] == 1)
                    {
                        NextX = x - b;
                        NextY = y + b;
                        BehindX = NextX;
                        BehindY = NextY + b;
                        //BehindX = x;
                        //BehindY = y;
                        getOut = 1;
                        return;
                    }
                    else
                    {
                        b++;
                        getOut = 0;
                    }
                }
            }
        }


        // Find Shoreline cells - withOUT tides  
        void FindBeachCells(int XStart)
        {
            // Determines locations of beach cells moving from left to right direction
            // This function will affect and determine the global arrays:  X[] and Y[]
            // This function calls FindNextCell
            // This will define TotalBeachCells for this time step

            int x, z, ystart;
            
            ystart = ymax - 1;
            x = XStart;

            // Two while loops finding the start position of the beach (0) and second position (1)            
            //while (AllBeach[x, ystart] == 0)
            while (AboveWater[x, ystart] == 0)
            {
                ystart -= 1;
            }

            // Step back to where partially full beach
            //ystart += 1;

            X[0] = XStart;
            Y[0] = ystart;

            //Need to give these some values for 'weathered rock'
            XBehind[0] = X[0];
            YBehind[0] = Y[0];

            //while (AllBeach[x + 1, ystart] == 0)
            while (AboveWater[x + 1, ystart] == 0)
            {
                ystart -= 1;
            }

            //ystart += 1;

            X[1] = XStart + 1;
            Y[1] = ystart;

            XBehind[1] = X[0];
            YBehind[1] = Y[0];

            //XYFile.Write("Iteration: " + "Z: " + "X: " + "Y: " + Environment.NewLine);

            //XYFile.Write(counter + " 0 " + X[0] + " " + Y[0] + Environment.NewLine
            //    + counter + " 1 " + X[1] + " " + Y[1] + Environment.NewLine);

            z = 1;

            while ((X[z] < pbEnd - 1) && (z < MaxBeachLength - 1))
            {
                z++;

                NextX = -2;
                NextY = -2;
                BehindX = -2;
                BehindY = -2;

                FindNextCell(X[z - 1], Y[z - 1], z - 1);
                X[z] = NextX;
                Y[z] = NextY;
                XBehind[z] = BehindX;
                YBehind[z] = BehindY;

                // If return to start point or go off left side of array, going the wrong direction
                // Jump off and start again closer to middle

                //Print to file X[] and Y[] Arrays
                //XYFile.Write(counter + " " + z + " " + X[z] + " " + Y[z] + Environment.NewLine);

                if ((NextX < 1) || ((NextX == X[0]) && (NextY == Y[0])) || (z > MaxBeachLength - 2))
                {
                    FellOffArray = 'y';
                    ZeroVars();
                    return;
                }
            }
            TotalBeachCells = z;
            FellOffArray = 'n';

            //XYFile.Close();
        }

        //void FindNextCell(int x, int y, int z)
        //{
        //    // Function to find next cell that is beach moving in the general positive X direction
        //    // changes global variables NextX and NextY, coordinates for the next beach cell
        //    // This function will use but not affect the global arrays:  AllBeach [][], X[], and Y[]

        //    // Came from left
        //    if ((Y[z - 1] == Y[z]) && (X[z - 1] == X[z] - 1))
        //    {
        //        // Top
        //        if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Right
        //        else if ((PercentFullSand[x + 1, y + 1] + PercentFullRock[x + 1, y + 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Right
        //        else if ((PercentFullSand[x + 1, y - 1] + PercentFullRock[x + 1, y - 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom
        //        else if ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Left
        //        else if ((PercentFullSand[x - 1, y - 1] + PercentFullRock[x - 1, y - 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        //// Left
        //        //else if ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0)
        //        //{
        //        //    NextX = x - 1;
        //        //    NextY = y;
        //        //    BehindX = NextX;
        //        //    BehindY = NextY - 1;
        //        //    //BehindX = x;
        //        //    //BehindY = y;
        //        //    return;
        //        //}
        //    }


        //    // Came from top left                
        //    else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z] - 1))
        //    {
        //        // Top Right
        //        if ((PercentFullSand[x + 1, y + 1] + PercentFullRock[x + 1, y + 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Right
        //        else if ((PercentFullSand[x + 1, y - 1] + PercentFullRock[x + 1, y - 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom
        //        else if ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Left
        //        else if ((PercentFullSand[x - 1, y - 1] + PercentFullRock[x - 1, y - 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        //// Top Left
        //        //else if ((PercentFullSand[x - 1, y + 1] + PercentFullRock[x - 1, y + 1]) > 0.0)
        //        //{
        //        //    NextX = x - 1;
        //        //    NextY = y + 1;
        //        //    BehindX = NextX - 1;
        //        //    BehindY = NextY;
        //        //    //BehindX = x;
        //        //    //BehindY = y;
        //        //    return;
        //        //}
        //    }


        //    // Came from above
        //    else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z]))
        //    {
        //        // Right
        //        if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Right
        //        else if ((PercentFullSand[x + 1, y - 1] + PercentFullRock[x + 1, y - 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom
        //        else if ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Left
        //        else if ((PercentFullSand[x - 1, y - 1] + PercentFullRock[x - 1, y - 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top left
        //        else if ((PercentFullSand[x - 1, y + 1] + PercentFullRock[x - 1, y + 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        //// Top
        //        //else if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0)
        //        //{
        //        //    NextX = x;
        //        //    NextY = y + 1;
        //        //    BehindX = NextX - 1;
        //        //    BehindY = NextY;
        //        //    //BehindX = x;
        //        //    //BehindY = y;
        //        //    return;
        //        //}
        //    }


        //    // Came from upper right
        //    else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z] + 1))
        //    {
        //        // Bottom Right
        //        if ((PercentFullSand[x + 1, y - 1] + PercentFullRock[x + 1, y - 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom
        //        else if ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX - 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom left
        //        else if ((PercentFullSand[x - 1, y - 1] + PercentFullRock[x - 1, y - 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Left
        //        else if ((PercentFullSand[x - 1, y + 1] + PercentFullRock[x - 1, y + 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top
        //        else if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        //// Right
        //        //else if ((PercentFullSand[x + 1, y + 1] + PercentFullRock[x + 1, y + 1]) > 0.0)
        //        //{
        //        //    NextX = x + 1;
        //        //    NextY = y + 1;
        //        //    BehindX = NextX;
        //        //    BehindY = NextY + 1;
        //        //    //BehindX = x;
        //        //    //BehindY = y;
        //        //    return;
        //        //}
        //    }

        //    // Came from right                
        //    else if ((Y[z - 1] == Y[z]) && (X[z - 1] == X[z] + 1))
        //    {
        //        // Bottom
        //        if ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom left
        //        else if ((PercentFullSand[x - 1, y - 1] + PercentFullRock[x - 1, y - 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Left
        //        else if ((PercentFullSand[x - 1, y + 1] + PercentFullRock[x - 1, y + 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top
        //        else if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Right
        //        else if ((PercentFullSand[x + 1, y + 1] + PercentFullRock[x + 1, y + 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        //// Right
        //        //else if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0)
        //        //{
        //        //    NextX = x + 1;
        //        //    NextY = y;
        //        //    BehindX = NextX;
        //        //    BehindY = NextY + 1;
        //        //    //BehindX = x;
        //        //    //BehindY = y;
        //        //    return;
        //        //}
        //    }

        //    // Came from lower right
        //    else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z] + 1))
        //    {
        //        // Bottom left
        //        if ((PercentFullSand[x - 1, y - 1] + PercentFullRock[x - 1, y - 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Left
        //        else if ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Left
        //        else if ((PercentFullSand[x - 1, y + 1] + PercentFullRock[x - 1, y + 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY + 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top
        //        else if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Right
        //        else if ((PercentFullSand[x + 1, y + 1] + PercentFullRock[x + 1, y + 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }


        //        else if (PercentFullSand[x + 2, y] + PercentFullRock[x + 2, y] > 0.0
        //            || PercentFullSand[x + 2, y - 1] + PercentFullRock[x + 2, y - 1] > 0.0
        //            || PercentFullSand[x + 2, y + 1] + PercentFullRock[x + 2, y + 1] > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }

        //        //// Bottom Right
        //        //else if ((PercentFullSand[x + 1, y - 1] + PercentFullRock[x + 1, y - 1]) > 0.0)
        //        //{
        //        //    NextX = x + 1;
        //        //    NextY = y - 1;
        //        //    BehindX = NextX + 1;
        //        //    BehindY = NextY;
        //        //    //BehindX = x;
        //        //    //BehindY = y;
        //        //    return;
        //        //}
        //    }

        //    // Came from below 
        //    else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z]))
        //    {
        //        // Left
        //        if ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top left
        //        else if ((PercentFullSand[x - 1, y + 1] + PercentFullRock[x - 1, y + 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top
        //        else if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Right
        //        else if ((PercentFullSand[x + 1, y + 1] + PercentFullRock[x + 1, y + 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Right
        //        else if ((PercentFullSand[x + 1, y - 1]) + PercentFullRock[x + 1, y - 1] > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        //// Below
        //        //else if ((PercentFullSand[x, y - 1]) + PercentFullRock[x, y - 1] > 0.0)
        //        //{
        //        //    NextX = x;
        //        //    NextY = y - 1;
        //        //    BehindX = NextX;
        //        //    BehindY = NextY - 1;
        //        //    //BehindX = x;
        //        //    //BehindY = y;
        //        //    return;
        //        //}
        //    }

        //    // Came from bottom left
        //    else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z] - 1))
        //    {
        //        // Top Left
        //        if ((PercentFullSand[x - 1, y + 1] + PercentFullRock[x - 1, y + 1]) > 0.0)
        //        {
        //            NextX = x - 1;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top
        //        else if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y + 1;
        //            BehindX = NextX + 1;
        //            BehindY = NextY;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Top Right
        //        else if ((PercentFullSand[x + 1, y + 1] + PercentFullRock[x + 1, y + 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y + 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Right
        //        else if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom Right
        //        else if ((PercentFullSand[x + 1, y - 1] + PercentFullRock[x + 1, y - 1]) > 0.0)
        //        {
        //            NextX = x + 1;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        // Bottom
        //        else if ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > 0.0)
        //        {
        //            NextX = x;
        //            NextY = y - 1;
        //            BehindX = NextX;
        //            BehindY = NextY - 1;
        //            //BehindX = x;
        //            //BehindY = y;
        //            return;
        //        }
        //        //// Bottom Left
        //        //else if ((PercentFullSand[x - 1, y - 1] + PercentFullRock[x - 1, y - 1]) > 0.0)
        //        //{
        //        //    NextX = x - 1;
        //        //    NextY = y - 1;
        //        //    BehindX = NextX;
        //        //    BehindY = NextY - 1;
        //        //    //BehindX = x;
        //        //    //BehindY = y;
        //        //    return;
        //        //}
        //    }
        //}



        // Rock Calculations (weathering)

        void FindNextCell(int x, int y, int z)
        {
            // Function to find next cell that is beach moving in the general positive X direction
            // changes global variables NextX and NextY, coordinates for the next beach cell
            // This function will use but not affect the global arrays:  AllBeach [][], X[], and Y[]

            // Came from left
            if ((Y[z - 1] == Y[z]) && (X[z - 1] == X[z] - 1))
            {
                // Top
                if ((AboveWater[x, y + 1]) == 1)
                {
                    NextX = x;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top Right
                else if ((AboveWater[x + 1, y + 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Right
                else if ((AboveWater[x + 1, y]) == 1)
                {
                    NextX = x + 1;
                    NextY = y;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom Right
                else if ((AboveWater[x + 1, y - 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom
                else if ((AboveWater[x, y - 1]) == 1)
                {
                    NextX = x;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom Left
                else if ((AboveWater[x - 1, y - 1]) == 1)
                {
                    NextX = x - 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                //// Left
                //else if ((Elevation[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0)
                //{
                //    NextX = x - 1;
                //    NextY = y;
                //    BehindX = NextX;
                //    BehindY = NextY - 1;
                //    //BehindX = x;
                //    //BehindY = y;
                //    return;
                //}
            }


            // Came from top left                
            else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z] - 1))
            {
                // Top Right
                if ((AboveWater[x + 1, y + 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Right
                else if ((AboveWater[x + 1, y]) == 1)
                {
                    NextX = x + 1;
                    NextY = y;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom Right
                else if ((AboveWater[x + 1, y - 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom
                else if ((AboveWater[x, y - 1]) == 1)
                {
                    NextX = x;
                    NextY = y - 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom Left
                else if ((AboveWater[x - 1, y - 1])  == 1)
                {
                    NextX = x - 1;
                    NextY = y - 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Left
                else if ((AboveWater[x - 1, y])  == 1)
                {
                    NextX = x - 1;
                    NextY = y;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                //// Top Left
                //else if ((Elevation[x - 1, y + 1] + PercentFullRock[x - 1, y + 1]) > 0.0)
                //{
                //    NextX = x - 1;
                //    NextY = y + 1;
                //    BehindX = NextX - 1;
                //    BehindY = NextY;
                //    //BehindX = x;
                //    //BehindY = y;
                //    return;
                //}
            }


            // Came from above
            else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z]))
            {
                // Right
                if ((AboveWater[x + 1, y]) == 1)
                {
                    NextX = x + 1;
                    NextY = y;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom Right
                else if ((AboveWater[x + 1, y - 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y - 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom
                else if ((AboveWater[x, y - 1]) == 1)
                {
                    NextX = x;
                    NextY = y - 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom Left
                else if ((AboveWater[x - 1, y - 1]) == 1)
                {
                    NextX = x - 1;
                    NextY = y - 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Left
                else if ((AboveWater[x - 1, y])  == 1)
                {
                    NextX = x - 1;
                    NextY = y;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top left
                else if ((AboveWater[x - 1, y + 1]) == 1)
                {
                    NextX = x - 1;
                    NextY = y + 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                //// Top
                //else if ((Elevation[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0)
                //{
                //    NextX = x;
                //    NextY = y + 1;
                //    BehindX = NextX - 1;
                //    BehindY = NextY;
                //    //BehindX = x;
                //    //BehindY = y;
                //    return;
                //}
            }


            // Came from upper right
            else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z] + 1))
            {
                // Bottom Right
                if ((AboveWater[x + 1, y - 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y - 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom
                else if ((AboveWater[x, y - 1])  == 1)
                {
                    NextX = x;
                    NextY = y - 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom left
                else if ((AboveWater[x - 1, y - 1]) == 1)
                {
                    NextX = x - 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Left
                else if ((AboveWater[x - 1, y]) == 1)
                {
                    NextX = x - 1;
                    NextY = y;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top Left
                else if ((AboveWater[x - 1, y + 1])  == 1)
                {
                    NextX = x - 1;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top
                else if ((AboveWater[x, y + 1]) == 1)
                {
                    NextX = x;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                //// Right
                //else if ((Elevation[x + 1, y + 1] + PercentFullRock[x + 1, y + 1]) > 0.0)
                //{
                //    NextX = x + 1;
                //    NextY = y + 1;
                //    BehindX = NextX;
                //    BehindY = NextY + 1;
                //    //BehindX = x;
                //    //BehindY = y;
                //    return;
                //}
            }

            // Came from right                
            else if ((Y[z - 1] == Y[z]) && (X[z - 1] == X[z] + 1))
            {
                // Bottom
                if ((AboveWater[x, y - 1]) == 1)
                {
                    NextX = x;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom left
                else if ((AboveWater[x - 1, y - 1]) == 1)
                {
                    NextX = x - 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Left
                else if ((AboveWater[x - 1, y]) == 1)
                {
                    NextX = x - 1;
                    NextY = y;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top Left
                else if ((AboveWater[x - 1, y + 1])  == 1)
                {
                    NextX = x - 1;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top
                else if ((AboveWater[x, y + 1]) == 1)
                {
                    NextX = x;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top Right
                else if ((AboveWater[x + 1, y + 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                //// Right
                //else if ((Elevation[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0)
                //{
                //    NextX = x + 1;
                //    NextY = y;
                //    BehindX = NextX;
                //    BehindY = NextY + 1;
                //    //BehindX = x;
                //    //BehindY = y;
                //    return;
                //}
            }

            // Came from lower right
            else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z] + 1))
            {
                // Bottom left
                if ((AboveWater[x - 1, y - 1]) == 1)
                {
                    NextX = x - 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Left
                else if ((AboveWater[x - 1, y]) == 1)
                {
                    NextX = x - 1;
                    NextY = y;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top Left
                else if ((AboveWater[x - 1, y + 1]) == 1)
                {
                    NextX = x - 1;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top
                else if ((AboveWater[x, y + 1]) == 1)
                {
                    NextX = x;
                    NextY = y + 1;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top Right
                else if ((AboveWater[x + 1, y + 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y + 1;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Right
                else if ((AboveWater[x + 1, y]) == 1)
                {
                    NextX = x + 1;
                    NextY = y;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }


                else if (AboveWater[x + 2, y] == 1
                    || AboveWater[x + 2, y - 1] == 1
                    || AboveWater[x + 2, y + 1] == 1)
                {
                    NextX = x + 1;
                    NextY = y;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }

                //// Bottom Right
                //else if ((Elevation[x + 1, y - 1] + PercentFullRock[x + 1, y - 1]) > 0.0)
                //{
                //    NextX = x + 1;
                //    NextY = y - 1;
                //    BehindX = NextX + 1;
                //    BehindY = NextY;
                //    //BehindX = x;
                //    //BehindY = y;
                //    return;
                //}
            }

            // Came from below 
            else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z]))
            {
                // Left
                if ((AboveWater[x - 1, y]) == 1)
                {
                    NextX = x - 1;
                    NextY = y;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top left
                else if ((AboveWater[x - 1, y + 1]) == 1)
                {
                    NextX = x - 1;
                    NextY = y + 1;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top
                else if ((AboveWater[x, y + 1] ) == 1)
                {
                    NextX = x;
                    NextY = y + 1;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top Right
                else if ((AboveWater[x + 1, y + 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y + 1;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Right
                else if ((AboveWater[x + 1, y]) == 1)
                {
                    NextX = x + 1;
                    NextY = y;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom Right
                else if ((AboveWater[x + 1, y - 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                //// Below
                //else if ((Elevation[x, y - 1]) + PercentFullRock[x, y - 1] > 0.0)
                //{
                //    NextX = x;
                //    NextY = y - 1;
                //    BehindX = NextX;
                //    BehindY = NextY - 1;
                //    //BehindX = x;
                //    //BehindY = y;
                //    return;
                //}
            }

            // Came from bottom left
            else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z] - 1))
            {
                // Top Left
                if ((AboveWater[x - 1, y + 1]) == 1)
                {
                    NextX = x - 1;
                    NextY = y + 1;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top
                else if ((AboveWater[x, y + 1]) == 1)
                {
                    NextX = x;
                    NextY = y + 1;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top Right
                else if ((AboveWater[x + 1, y + 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Right
                else if ((AboveWater[x + 1, y]) == 1)
                {
                    NextX = x + 1;
                    NextY = y;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom Right
                else if ((AboveWater[x + 1, y - 1]) == 1)
                {
                    NextX = x + 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Bottom
                else if ((AboveWater[x, y - 1]) == 1)
                {
                    NextX = x;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                //// Bottom Left
                //else if ((Elevation[x - 1, y - 1] + PercentFullRock[x - 1, y - 1]) > 0.0)
                //{
                //    NextX = x - 1;
                //    NextY = y - 1;
                //    BehindX = NextX;
                //    BehindY = NextY - 1;
                //    //BehindX = x;
                //    //BehindY = y;
                //    return;
                //}
            }
        }

        
        
        
        void FindRockCells(int XStart)
        {
         //LMV
         //Determines locations of rock cells moving from left to right direction
         //This function will affect and determine the global arrays:  XRock[] and YRock[]
         //This function calls FindNextRockCell
         //This will define TotalRockCells for this time step
        
            int x, z, ystart;
            //StreamWriter XYRockFile = new StreamWriter("TEST_FILES/XYRock.dat");

            // Starting at left end, find the x - value for first cell that is 'allbeach'
            ystart = ymax - 1; 
            x = XStart;

            // Two while loops finding the start position of the Rock (0) and second position (1)
            while (AllRock[x, ystart] == 0)
            {
                ystart -= 1;
            }

            // Step back to where partially full beach
            ystart += 1;

            YRock[0] = ystart;
            XRock[0] = XStart;

            //Need to give these some values for 'weathered rock'
            XRockBehind[0] = XRock[0];
            YRockBehind[0] = YRock[0];

            while (AllRock[x + 1, ystart] == 0)
            {
                ystart -= 1;
            }

            ystart += 1;

            YRock[1] = ystart;
            XRock[1] = XStart + 1;

            XRockBehind[1] = XRock[0];
            YRockBehind[1] = YRock[0];


           // XYRockFile.Write("Iteration: " + "Z: " + "X: " + "Y: " + Environment.NewLine);

           // XYRockFile.Write(counter + " 0 " + XRock[0] + " " + YRock[0] + Environment.NewLine
           // + counter + " 1 " + XRock[1] + " " + YRock[1] + Environment.NewLine);
            
            z = 1;


            while ((XRock[z] < pbEnd - 1) && (z < MaxBeachLength - 1))
            {
                z++;

                NextRockX = -2;
                NextRockY = -2;
                BehindRockX = -2;
                BehindRockY = -2;

                FindNextRockCell(XRock[z - 1], YRock[z - 1], z - 1);
                XRock[z] = NextRockX;
                YRock[z] = NextRockY;
                XRockBehind[z] = BehindRockX;
                YRockBehind[z] = BehindRockY;

                //Print to file XRock[] and YRock[] Arrays
                // XYRockFile.Write(counter + " " + z + " " + XRock[z] + " " + YRock[z] + Environment.NewLine);

                // If return to start point or go off left side of array, going the wrong direction
                // Jump off and start again closer to middle
                if ((NextRockX < 1) || ((NextRockX == XRock[0]) && (NextRockY == YRock[0])) || (z > MaxBeachLength - 2))
                {
                    FellOffRockArray = 'y';
                    ZeroVars();
                    return;
                }
            }

            TotalRockCells = z;
            FellOffRockArray = 'n';

            //XYRockFile.Close();
        }

        //void FindNextRockCell(int x, int y, int z)
        //{
        //    // Function to find next cell that is rock moving in the general positive X direction     
        //    // changes global variables NextRockX and NextRockY, coordinates for the next beach cell       
        //    // This function will use but not affect the global arrays:  AllRock [][], XRock[], and YRock[]

        //    // Came from left
        //    if ((YRock[z - 1] == YRock[z]) && (XRock[z - 1] == XRock[z] - 1))
        //    {
        //        if (PercentFullRock[x, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY - 1;
        //            //BehindRockX = NextRockX;
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1;
        //            //BehindRockX = NextRockX;
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1;
        //            //BehindRockX = NextRockX;
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1;
        //            //BehindRockX = NextRockX;
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY - 1;
        //            //BehindRockX = NextRockX;
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY - 1;
        //            //BehindRockX = NextRockX;
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }

        //    }

        //    // Came from upper left
        //    else if ((YRock[z - 1] == YRock[z] + 1) && (XRock[z - 1] == XRock[z] - 1))
        //    {
        //        if (PercentFullRock[x + 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //    }

        //    // Came from above
        //    else if ((YRock[z - 1] == YRock[z] + 1) && (XRock[z - 1] == XRock[z]))
        //    {
        //        if (PercentFullRock[x + 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1;
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1;
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //    }

        //    // Came from upper right
        //    else if ((YRock[z - 1] == YRock[z] + 1) && (XRock[z - 1] == XRock[z] + 1))
        //    {
        //        if (PercentFullRock[x + 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1;
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX - 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //    }

        //    // Came from right
        //    else if ((YRock[z - 1] == YRock[z]) && (XRock[z - 1] == XRock[z] + 1))
        //    {
        //        if (PercentFullRock[x, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX;
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //    }

        //    // Came from lower right
        //    else if ((XRock[z - 1] == XRock[z] - 1) && (YRock[z - 1] == YRock[z] + 1))
        //    {
        //        if (PercentFullRock[x - 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x - 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY + 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX + 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX + 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX + 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }

        //    }

        //    // Came from below
        //    else if ((YRock[z - 1] == YRock[z] - 1) && (XRock[z - 1] == XRock[z]))
        //    {
        //        if (PercentFullRock[x - 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX + 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;

        //        }
        //        else if (PercentFullRock[x - 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX + 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX + 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX + 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //    }


        //    // Came from lower left
        //    else if ((YRock[z - 1] == YRock[z] - 1) && (XRock[z - 1] == XRock[z] - 1))
        //    {
        //        if (PercentFullRock[x - 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x - 1;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX + 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY; 
        //            //BehindRockX = NextRockX + 1; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y + 1] > 0.0)
        //        {
        //            NextRockY = y + 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y] > 0.0)
        //        {
        //            NextRockY = y;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x + 1, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x + 1;
        //            //BehindRockY = NextRockY - 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //        else if (PercentFullRock[x, y - 1] > 0.0)
        //        {
        //            NextRockY = y - 1;
        //            NextRockX = x;
        //            //BehindRockY = NextRockY - 1; 
        //            //BehindRockX = NextRockX; 
        //            BehindRockX = x;
        //            BehindRockY = y;
        //            return;
        //        }
        //    }
        //}

        void FindNextRockCell(int x, int y, int z)
        {
            // Function to find next cell that is rock moving in the general positive X direction   
            // changes global variables NextRockX and NextRockY, coordinates for the next beach cell       
            // This function will use but not affect the global arrays:  AllRock [][], XRock[], and YRock[]

            // Came from left
            if ((YRock[z - 1] == YRock[z]) && (XRock[z - 1] == XRock[z] - 1))
            {
                if (PercentFullRock[x, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x;
                    BehindRockY = NextRockY - 1;
                    BehindRockX = NextRockX;
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1;
                    BehindRockX = NextRockX;
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1;
                    BehindRockX = NextRockX;
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1;
                    BehindRockX = NextRockX;
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x;
                    BehindRockY = NextRockY - 1;
                    BehindRockX = NextRockX;
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY - 1;
                    BehindRockX = NextRockX;
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }

            }

            // Came from upper left
            else if ((YRock[z - 1] == YRock[z] + 1) && (XRock[z - 1] == XRock[z] - 1))
            {
                if (PercentFullRock[x + 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
            }

            // Came from above
            else if ((YRock[z - 1] == YRock[z] + 1) && (XRock[z - 1] == XRock[z]))
            {
                if (PercentFullRock[x + 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1;
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1;
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
            }

            // Came from upper right
            else if ((YRock[z - 1] == YRock[z] + 1) && (XRock[z - 1] == XRock[z] + 1))
            {
                if (PercentFullRock[x + 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1;
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX - 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
            }

            // Came from right
            else if ((YRock[z - 1] == YRock[z]) && (XRock[z - 1] == XRock[z] + 1))
            {
                if (PercentFullRock[x, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX;
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
            }

            // Came from lower right
            else if ((XRock[z - 1] == XRock[z] - 1) && (YRock[z - 1] == YRock[z] + 1))
            {
                if (PercentFullRock[x - 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x - 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY + 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX + 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX + 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX + 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }

            }

            // Came from below
            else if ((YRock[z - 1] == YRock[z] - 1) && (XRock[z - 1] == XRock[z]))
            {
                if (PercentFullRock[x - 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX + 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;

                }
                else if (PercentFullRock[x - 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX + 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX + 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX + 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
            }


            // Came from lower left
            else if ((YRock[z - 1] == YRock[z] - 1) && (XRock[z - 1] == XRock[z] - 1))
            {
                if (PercentFullRock[x - 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x - 1;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX + 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x;
                    BehindRockY = NextRockY; 
                    BehindRockX = NextRockX + 1; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y + 1] > 0.0)
                {
                    NextRockY = y + 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y] > 0.0)
                {
                    NextRockY = y;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x + 1, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x + 1;
                    BehindRockY = NextRockY - 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
                else if (PercentFullRock[x, y - 1] > 0.0)
                {
                    NextRockY = y - 1;
                    NextRockX = x;
                    BehindRockY = NextRockY - 1; 
                    BehindRockX = NextRockX; 
                    //BehindRockX = x;
                    //BehindRockY = y;
                    return;
                }
            }
        }   

        void RockCalculations()
        {
        // For each Rock cell j, moves along the beach and determines distance from rock to beach and amount of rock to weather
        // This function calls FindNearestBeach and WeatherRock                 
        // This function will use but not adjust the variable TotalRockCells        
        // Determines the total amount of rock weathered in one time step 

            int j;
            double TotalAmountWeathered = 0.0;
            CurrentPercentFine = 0;

            for (j = 0; j <= TotalRockCells; j++)
            {
                FindNearestBeach(j);
                WeatherRock(j);
                TotalAmountWeathered += AmountWeathered[j];

                if (TypeOfRock[XRock[j], YRock[j]] == 'f')
                {
                    CurrentPercentFine = PercentFineFast;
                }
                else if (TypeOfRock[XRock[j], YRock[j]] == 's')
                {
                    CurrentPercentFine = PercentFineSlow;
                }
                else
                {
                    MessageBox.Show("Problem with 'Rock Calculation' - CurrentPercentFine");
                }

                if (AmountWeathered[j] > 0.0 && CurrentPercentFine > 0.0)
                {
                    RemoveFines(j, (CurrentPercentFine * AmountWeathered[j]));
                }
            }
        }

        void FindNearestBeach(int j)
        {
            // Calculates the Euclidean distance between Rock and Beach for entire beach array
            // Finds the minimum beach to rock distance                     
            // This function will use but not adjust the global arrays: X[], Y[], XRock[], YRock[], PercentFullSand[][]         
            // This function will use but not adjust the variables MinDistanceToBeach and TotalBeachCells 

            int i;
            double DeltaX, DeltaY;
            int LookStart, LookEnd;

            MinDistanceToBeach[j] = BigDistanceToBeach;

            // Do a full sweep every now and then
            if (counter % TimeToSweepFullBeach == 0)
            {
                for (i = 0; i <= TotalBeachCells; i++)
                {
                    // Vertical Distance 
                    if (Y[i] != YRock[j])
                    {
                        //Saying that all cells will be max cell width, so can just take PFS out of this equation
                        //DeltaY = ((Y[i] - YRock[j] - 1) + (PercentFullSand[X[i], Y[i]] + PercentFullSand[XRock[j], YRock[j]])) * CellWidth;
                        DeltaY = (Y[i] - YRock[j] - 1) * CellWidth;
                    }
                    else
                    {
                        //DeltaY = ((PercentFullSand[X[i], Y[i]]) * CellWidth);
                        DeltaY = CellWidth;
                    }

                    // Horizontal Distance
                    if (XRock[j] <= X[i])
                    {
                        DeltaX = (X[i] - XRock[j]) * CellWidth;
                    }
                    else
                    {
                        DeltaX = (XRock[j] - X[i]) * CellWidth;
                    }


                    DistanceToBeach[j] = Math.Sqrt((DeltaX * DeltaX) + (DeltaY * DeltaY));

                    if (DistanceToBeach[j] < MinDistanceToBeach[j])
                    {
                        MinDistanceToBeach[j] = DistanceToBeach[j];
                        ClosestBeach[j] = i;
                    }
                }
            }

            else
            // LookDist allows the program to skip the full beach sweep at every iteration by looking at
            // the location of the previous closest beach and sweeping out a small arc plus or minus LookDist
            {

                if (ClosestBeach[j] - LookDist >= 0)
                {
                    LookStart = ClosestBeach[j] - LookDist;
                }
                // Only sweep right when on left end
                else
                {
                    LookStart = 0;
                }

                if (ClosestBeach[j] + LookDist <= TotalBeachCells)
                {
                    LookEnd = ClosestBeach[j] + LookDist;
                }
                // Only sweep left when at right end
                else
                {
                    LookEnd = TotalBeachCells;
                }
                for (i = LookStart; i < LookEnd; i++)
                {
                    if (Y[i] != YRock[j])
                    {
                        //DeltaY = ((Y[i] - YRock[j] - 1) + (PercentFullSand[X[i], Y[i]] + PercentFullSand[XRock[j], YRock[j]])) * CellWidth;
                        DeltaY = (Y[i] - YRock[j] - 1) * CellWidth;
                    }
                    else
                    {
                        //DeltaY = (PercentFullSand[X[i], Y[i]]) * CellWidth;
                        DeltaY = CellWidth;
                    }
                    // Horizontal distance
                    if (XRock[j] <= X[i])
                    {
                        DeltaX = (X[i] - XRock[j]) * CellWidth;
                    }
                    else
                    {
                        DeltaX = (XRock[j] - X[i]) * CellWidth;
                    }

                    DistanceToBeach[j] = Math.Sqrt(DeltaY * DeltaY + DeltaX * DeltaX);

                    if (DistanceToBeach[j] < MinDistanceToBeach[j])
                    {
                        MinDistanceToBeach[j] = DistanceToBeach[j];
                        ClosestBeach[j] = i;
                    }
                }
            }
        }

        void WeatherRock(int j)
        {
        // With Cliffs
        // Fuction changes PercentFullRock[][] and PercentFullSand[][] along the rock beach interface only
        // At this point, weathering rate is pretty arbitrary                       
        // Fuction also changes AllRock[][]                                     
        // Weathering rate changes along the shore, 'f' = fast weather, 's' = slow weathering           
        // Function uses (but does not change) TypeOfRock[][] to determine rate             
        
            double WeatheringRatePerYear;
            
            // Slow rock weathering
            if (TypeOfRock[XRock[j], YRock[j]] == 's')
            {
                // Think in terms of Vertical Equivalence
                if ((MinDistanceToBeach[j] / CellWidth) <= NoWeathering)
                {
                    // Exponential weathering based on sed cover
                    WeatheringRatePerYear = SlowWeatherCoeff * (Math.Exp((-MinDistanceToBeach[j]) / CellWidth));                    
                }
                else
                {
                    WeatheringRatePerYear = 0;
                }
            }

            // Fast rock weathering
            else if (TypeOfRock[XRock[j], YRock[j]] == 'f') 
            {
                // Think in terms of vertical equivalence
                if ((MinDistanceToBeach[j] / CellWidth) <= NoWeathering)
                {
                    //Exponential weathering based on sed cover
                    WeatheringRatePerYear = FastWeatherCoeff * (Math.Exp((-MinDistanceToBeach[j]) / CellWidth));
                }
                else
                {
                    WeatheringRatePerYear = 0;
                }
            }

            else
            {
                WeatheringRatePerYear = 0;
            }

            // Amount weathering per time step (Percent weathered which correlates with TimeStepValue)
            AmountWeathered[j] = ((WeatheringRatePerYear * TimeStepValue) / 365) / CellWidth;  

            if (PercentFullRock[XRock[j], YRock[j]] >= AmountWeathered[j])
            {
                PercentFullRock[XRock[j], YRock[j]] -= AmountWeathered[j];
                
                //Include cliff height
                //PercentFullSand[XRock[j], YRock[j]] += AmountWeathered[j] + (AmountWeathered[j] *(CliffHeight/DepthShoreface)*(1-PercentFineFast));
                PercentFullSand[XRock[j], YRock[j]] += AmountWeathered[j] + (AmountWeathered[j] * (CliffHeight / DepthShoreface) * (1 - PercentFineFast));

                if (PercentFullRock[XRock[j], YRock[j]] < MaxFillCell)
                {
                    AllRock[XRock[j], YRock[j]] = 0;
                }                
            }

            else if (PercentFullRock[XRock[j], YRock[j]] < AmountWeathered[j])
            {
                if ((PercentFullRock[XRock[j], YRock[j]] + PercentFullRock[XRockBehind[j], YRockBehind[j]]) >= AmountWeathered[j])
                {
                    AllRock[XRockBehind[j], YRockBehind[j]] = 0;
                    PercentFullRock[XRockBehind[j], YRockBehind[j]] -= (AmountWeathered[j] - PercentFullRock[XRock[j], YRock[j]]);
                    PercentFullSand[XRockBehind[j], YRockBehind[j]] += (AmountWeathered[j] - PercentFullRock[XRock[j], YRock[j]] + ((AmountWeathered[j] - PercentFullRock[XRock[j], YRock[j]]) * (CliffHeight / DepthShoreface) * (1 - CurrentPercentFine)));

                    PercentFullSand[XRock[j], YRock[j]] += PercentFullRock[XRock[j], YRock[j]] + (PercentFullRock[XRock[j], YRock[j]] * (CliffHeight / DepthShoreface) * (1 - CurrentPercentFine));
                    PercentFullRock[XRock[j], YRock[j]] = 0.0;   
                }
                else
                {
                    PauseRun(-1, -1, j);
                    PercentFullSand[XRock[j], YRock[j]] += PercentFullRock[XRock[j], YRock[j]];
                    PercentFullRock[XRock[j], YRock[j]] = 0.0;
                }
            }

            if (PercentFullSand[XRock[j], YRock[j]] < 0.0)
            {
                PercentFullSand[XRock[j], YRock[j]] = 0.0;
            }

            // After weathering, lose a percentage of weathered rock in the closest beach cell
            // This represents fine grained material that does not stay in nearshore system

            if ((AmountWeathered[j] > 0.0) && (TypeOfRock[XRock[j], YRock[j]] == 'f'))
            {
                PercentFullSand[X[ClosestBeach[j]], Y[ClosestBeach[j]]] -= PercentFineFast * AmountWeathered[j];
            }

            if ((AmountWeathered[j] > 0.0) && (TypeOfRock[XRock[j], YRock[j]] == 's'))
            {
                PercentFullSand[X[ClosestBeach[j]], Y[ClosestBeach[j]]] -= PercentFineSlow * AmountWeathered[j];
            }
        }

        void RemoveFines(int j, double Fines)
        {
            //// After weathering, lose a percentage of weathered rock in the closest beach cell
            //// This represents fine grained material that does not stay in nearshore system 
            //// Note, if closest beach cell doesn't have enough, take from cell behind.
            //// if both don't have enough, take from the cells in which you created sed earlier.
            //// those don't have enough, just empty them

            //int takefrom;
            //double Available;

            ////Fines from Percentage to volume
            //Fines = Fines * CellWidth * TElevationCS[X[j], Y[j]];
            
            //if (ClosestBeach[j] > 0 && ClosestBeach[j] < pbEnd && ClosestBeach[j] > 0 && ClosestBeach[j] < ymax)
            //{
            //    if (Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]]] >= Fines)
            //    {
            //        Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]]] -= Fines;

            //        if ((Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]]]) > WaterLevel)
            //        {
            //            AboveWater[X[ClosestBeach[j]], Y[ClosestBeach[j]]] = 1;
            //        }
            //        else
            //        {
            //            AboveWater[X[ClosestBeach[j]], Y[ClosestBeach[j]]] = 0;
            //        }
            //    }
            //    else if (Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]]] + Volume[XBehind[ClosestBeach[j]], YBehind[ClosestBeach[j]]] >= Fines)
            //    {
            //        Volume[XBehind[ClosestBeach[j]], YBehind[ClosestBeach[j]]] -= (Fines - Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]]]);
            //        Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]]] = 0;

            //        if ((Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]]]) > WaterLevel)
            //        {
            //            AboveWater[X[ClosestBeach[j]], Y[ClosestBeach[j]]] = 1;
            //        }
            //        else
            //        {
            //            AboveWater[X[ClosestBeach[j]], Y[ClosestBeach[j]]] = 0;
            //        }

            //        if ((Volume[XBehind[ClosestBeach[j]], YBehind[ClosestBeach[j]]]) > WaterLevel)
            //        {
            //            AboveWater[XBehind[ClosestBeach[j]], YBehind[ClosestBeach[j]]] = 1;
            //        }
            //        else
            //        {
            //            AboveWater[XBehind[ClosestBeach[j]], YBehind[ClosestBeach[j]]] = 0;
            //        }
            //    }

            //    // Try to find enough...
            //    else if (Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] + 1]
            //        + Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]] + 1]
            //        + Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] + 1]
            //        + Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]]]
            //        + Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]]]
            //        + Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] - 1]
            //        + Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]] - 1]
            //        + Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] - 1]
            //        >= 0)
            //    {
            //        Available = Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]]]
            //            + Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] + 1]
            //        + Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]] + 1]
            //        + Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] + 1]
            //        + Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]]]
            //        + Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]]]
            //        + Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] - 1]
            //        + Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]] - 1]
            //        + Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] - 1];

            //        if (Available > Fines)
            //        {
            //            Available = Fines;
            //        }

            //        takefrom = 0;

            //        if (Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] + 1] > 0) takefrom++;
            //        if (Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]] + 1] > 0) takefrom++;
            //        if (Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] + 1] > 0) takefrom++;
            //        if (Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]]] > 0) takefrom++;
            //        if (Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]]] > 0) takefrom++;
            //        if (Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] - 1] > 0) takefrom++;
            //        if (Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]] - 1] > 0) takefrom++;
            //        if (Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] - 1] > 0) takefrom++;

            //        if (takefrom > 0)
            //        {
            //            if (Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] + 1] > 0)
            //            {
            //                Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] + 1] -= Available / takefrom;
            //                AboveWater[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] + 1] = 0;
            //            }
            //            if (Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]] + 1] > 0)
            //            {
            //                Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]] + 1] -= Available / takefrom;
            //                AboveWater[X[ClosestBeach[j]], Y[ClosestBeach[j]] + 1] = 0;
            //            }
            //            if (Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] + 1] > 0)
            //            {
            //                Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] + 1] -= Available / takefrom;
            //                AboveWater[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] + 1] = 0;
            //            }
            //            if (Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]]] > 0)
            //            {
            //                Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]]] -= Available / takefrom;
            //                AboveWater[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]]] = 0;
            //            }
            //            if (Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]]] > 0)
            //            {
            //                Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]]] -= Available / takefrom;
            //                AboveWater[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]]] = 0;
            //            }
            //            if (Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] - 1] > 0)
            //            {
            //                Volume[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] - 1] -= Available / takefrom;
            //                AboveWater[X[ClosestBeach[j]] - 1, Y[ClosestBeach[j]] - 1] = 0;
            //            }
            //            if (Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]] - 1] > 0)
            //            {
            //                Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]] - 1] -= Available / takefrom;
            //                AboveWater[X[ClosestBeach[j]], Y[ClosestBeach[j]] - 1] = 0;
            //            }
            //            if (Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] - 1] > 0)
            //            {
            //                Volume[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] - 1] -= Available / takefrom;
            //                AboveWater[X[ClosestBeach[j]] + 1, Y[ClosestBeach[j]] - 1] = 0;
            //            }
            //        }
            //        else // if can't find enough, just remove what's available
            //        {
            //            Volume[X[ClosestBeach[j]], Y[ClosestBeach[j]]] = 0;
            //            Volume[XBehind[ClosestBeach[j]], YBehind[ClosestBeach[j]]] = 0;

            //            AboveWater[X[ClosestBeach[j]], Y[ClosestBeach[j]]] = 0;
            //            AboveWater[XBehind[ClosestBeach[j]], YBehind[ClosestBeach[j]]] = 0;
            //        }
            //    }
            //}
        }
        
        

        // Full or Empty            
        void OopsImFull(int x, int y)
        {
            //// If a cell is overfull, push beach out in new direction 
            //// Completely revised 5/20/02 sandrevt.c to resolve 0% full problems, etc.    
            //// New approach:  put sand wherever 0% full in adjacent cells     
            //// if not 0% full, then fill all non-allbeach 
            //// Function adjusts primary data arrays:  
            //// AllBeach[][] and PercentFullSand[][]   
            //// LMV add rock adjustments                       

            //int fillcells = 0;
            //int fillcells2 = 0;

            //if (x < pbEnd - 2)
            //{
            //    // find out how many cells will be filled up
            //    if (y > 0 && (PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) == 0.0)
            //    {
            //        fillcells += 1;
            //    }
            //    if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) == 0.0)
            //    {
            //        fillcells += 1;
            //    }
            //    if (x > 0 && (PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) == 0.0)
            //    {
            //        fillcells += 1;
            //    }
            //    if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) == 0.0)
            //    {
            //        fillcells += 1;
            //    }

            //    if (fillcells > 0)
            //    {
            //        // Now Move Sediment
            //        if (y > 0 && (PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) == 0.0)
            //        {
            //            PercentFullSand[x, y - 1] += ((PercentFullSand[x, y] + PercentFullRock[x, y]) - MaxFillCell) / fillcells;
            //        }

            //        if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) == 0.0)
            //        {
            //            PercentFullSand[x, y + 1] += ((PercentFullSand[x, y] + PercentFullRock[x, y]) - MaxFillCell) / fillcells;
            //        }

            //        if (x > 0 && (PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) == 0.0)
            //        {
            //            PercentFullSand[x - 1, y] += ((PercentFullSand[x, y] + PercentFullRock[x, y]) - MaxFillCell) / fillcells;
            //        }

            //        if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) == 0.0)
            //        {
            //            PercentFullSand[x + 1, y] += ((PercentFullSand[x, y] + PercentFullRock[x, y]) - MaxFillCell) / fillcells;
            //        }
            //    }

            //    else
            //    {
            //        // No fully empty neighbors, so distribute to partially full neighbors

            //        if (y > 0 && (PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) < MaxFillCell)
            //        {
            //            fillcells2 += 1;
            //        }
            //        if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) < MaxFillCell)
            //        {
            //            fillcells2 += 1;
            //        }
            //        if (x > 0 && (PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) < MaxFillCell)
            //        {
            //            fillcells2 += 1;
            //        }
            //        if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) < MaxFillCell)
            //        {
            //            fillcells2 += 1;
            //        }


            //        if (fillcells2 > 0)
            //        {
            //            if ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) < MaxFillCell)
            //            {
            //                PercentFullSand[x, y - 1] += ((PercentFullSand[x, y] + PercentFullRock[x, y]) - MaxFillCell) / fillcells2;
            //            }

            //            if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) < MaxFillCell)
            //            {
            //                PercentFullSand[x, y + 1] += ((PercentFullSand[x, y] + PercentFullRock[x, y]) - MaxFillCell) / fillcells2;
            //            }

            //            if ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) < MaxFillCell)
            //            {
            //                PercentFullSand[x - 1, y] += ((PercentFullSand[x, y] + PercentFullRock[x, y]) - MaxFillCell) / fillcells2;
            //            }

            //            if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) < MaxFillCell)
            //            {
            //                PercentFullSand[x + 1, y] += ((PercentFullSand[x, y] + PercentFullRock[x, y]) - MaxFillCell) / fillcells2;
            //            }
            //        }
            //    }

            //    if (PercentFullSand[x, y] + PercentFullRock[x, y] >= MaxFillCell)
            //    {
            //        AllBeach[x, y] = 1;
            //    }

            //    PercentFullSand[x, y] = MaxFillCell - PercentFullRock[x, y];
            //}
        }

        void OopsImEmpty(int x, int y)
        {
            //// If a cell is under-full, this will find source for desparity and move brach in
            //// Function completly changed 5/21/02 sandrevt.c              
            //// New Approach - steal from all neighboring AllBeach cells       
            //// Backup plan - steal from all neighboring percent full > 0      
            //// Function adjusts primary data arrays:                      
            //// AllBeach[][] and PercentFullSand[][]                   
            //// LMV Needs to be adjusted -- can't take sand from rock cells, uses AllRock[][]

            //int emptycells = 0;
            //int emptycells2 = 0;

            ////if (debug8) printf("\n  OOPS I'm EMPTY!  X: %d  Y: %d PFS: %f PFR: %f", x, y, PercentFullSand[x][y], PercentFullRock[x][y]);
            //if (x < pbEnd - 2)
            //{

            //    if (y > 0 && (AllBeach[x, y - 1] == 1) && (PercentFullRock[x, y - 1] == 0.0))
            //    {
            //        emptycells += 1;
            //    }
            //    if ((AllBeach[x, y + 1] == 1) && (PercentFullRock[x, y + 1] == 0.0))
            //    {
            //        emptycells += 1;
            //    }
            //    if ((x > 0 && AllBeach[x - 1, y] == 1) && (PercentFullRock[x - 1, y] == 0.0))
            //    {
            //        emptycells += 1;
            //    }
            //    if ((AllBeach[x + 1, y] == 1) && (PercentFullRock[x + 1, y] == 0.0))
            //    {
            //        emptycells += 1;
            //    }

            //    if (emptycells > 0)
            //    {
            //        // Now Move Sediment

            //        if (y > 0 && (AllBeach[x, y - 1] == 1) && (PercentFullRock[x, y - 1] == 0.0))
            //        {
            //            PercentFullSand[x, y - 1] += PercentFullSand[x, y] / emptycells;
            //            AllBeach[x, y - 1] = 0;

            //            //if (debug8) printf("  E MOVEDBACK\n");
            //            //if (debug8) printf("  PFR behind: %f\n", PercentFullRock[x - 1][y]);
            //            //if (debug8a && PercentFullSand[x - 1][y] < 0.0)
            //            //    printf("PFS went Negative in OopsI'mEmpty x-1: %d y:%d %f \n", x - 1, y, PercentFullSand[x - 1][y]);
            //            //if (debug8a && PercentFullSand[x - 1][y] > 1.0)
            //            //    printf("PFS went >1 in OopsI'mEmpty x-1: %d y:%d %f \n", x - 1, y, PercentFullSand[x - 1][y]);
            //        }



            //        if ((AllBeach[x, y + 1] == 1) && (PercentFullRock[x, y + 1] == 0.0))
            //        {
            //            PercentFullSand[x, y + 1] += PercentFullSand[x, y] / emptycells;
            //            AllBeach[x, y + 1] = 0;

            //            //if (debug8) printf("  E MOVEDUP\n");
            //            //if (debug8) printf("  PFR up: %f\n", PercentFullRock[x + 1][y]);
            //            //if (debug8a && PercentFullSand[x + 1][y] < 0.0)
            //            //    printf("PFS went Negative in OopsI'mEmpty x+1: %d y:%d %f \n", x + 1, y, PercentFullSand[x + 1][y]);
            //            //if (debug8a && PercentFullSand[x + 1][y] > 1.0)
            //            //    printf("PFS went >1 in OopsI'mEmpty x+1: %d y:%d %f \n", x + 1, y, PercentFullSand[x + 1][y]);
            //        }

            //        if (x > 0 && (AllBeach[x - 1, y] == 1) && (PercentFullRock[x - 1, y] == 0.0))
            //        {
            //            PercentFullSand[x - 1, y] += PercentFullSand[x, y] / emptycells;
            //            AllBeach[x - 1, y] = 0;

            //            //if (debug8) printf("  E MOVEDLEFT\n");
            //            //if (debug8) printf("  PFR left: %f\n", PercentFullRock[x][y - 1]);
            //            //if (debug8a && PercentFullSand[x][y - 1] < 0.0)
            //            //    printf("PFS went Negative in OopsI'mEmpty x: %d y-1:%d %f \n", x, y - 1, PercentFullSand[x][y - 1]);
            //            //if (debug8a && PercentFullSand[x][y - 1] > 1.0)
            //            //    printf("PFS went >1 in OopsI'mEmpty x: %d y-1:%d %f \n", x, y - 1, PercentFullSand[x][y - 1]);
            //        }

            //        if ((AllBeach[x + 1, y] == 1) && (PercentFullRock[x + 1, y] == 0.0))
            //        {
            //            PercentFullSand[x + 1, y] += PercentFullSand[x, y] / emptycells;
            //            AllBeach[x + 1, y] = 0;

            //            //if (debug8) printf("  E MOVEDRIGHT\n");
            //            //if (debug8) printf("  PFR right: %f\n", PercentFullRock[x][y + 1]);
            //            //if (debug8a && PercentFullSand[x][y + 1] < 0.0)
            //            //    printf("PFS went Negative in OopsI'mEmpty x: %d y+1:%d %f \n", x, y + 1, PercentFullSand[x][y + 1]);
            //            //if (debug8a && PercentFullSand[x][y - 1] > 1.0)
            //            //    printf("PFS went >1 in OopsI'mEmpty x: %d y-1:%d %f \n", x, y - 1, PercentFullSand[x][y - 1]);
            //        }
            //    }

            //    else
            //    {
            //        // No full neighbors, so take away from partially full neighbors

            //        if (y > 0 && PercentFullSand[x, y - 1] > 0.0)
            //        {
            //            emptycells2 += 1;
            //        }
            //        if (PercentFullSand[x, y + 1] > 0.0)
            //        {
            //            emptycells2 += 1;
            //        }
            //        if (x > 0 && PercentFullSand[x - 1, y] > 0.0)
            //        {
            //            emptycells2 += 1;
            //        }
            //        if (PercentFullSand[x + 1, y] > 0.0)
            //        {
            //            emptycells2 += 1;
            //        }

            //        //if (debug8) printf("no full neighbors, counted %d partials\n", emptycells2);

            //        if (emptycells2 > 0)
            //        {
            //            if (y > 06 && PercentFullSand[x, y - 1] > 0.0)
            //            {
            //                PercentFullSand[x, y - 1] += PercentFullSand[x, y] / emptycells2;

            //                //if (debug8) printf("  E NOTFULL MOVEDBACK\n");
            //                //if (debug8) printf("  PFR behind: %f\n", PercentFullRock[x - 1][y]);
            //                //if (debug8a && PercentFullSand[x - 1][y] < 0.0)
            //                //    printf("PFS went Negative in OopsI'mEmpty x-1: %d y:%d %f \n", x - 1, y, PercentFullSand[x - 1][y]);
            //                //if (debug8a && PercentFullSand[x - 1][y] > 1.0)
            //                //    printf("PFS went >1 in OopsI'mEmpty x-1: %d y:%d %f \n", x - 1, y, PercentFullSand[x - 1][y]);
            //            }

            //            if (PercentFullSand[x, y + 1] > 0.0)
            //            {
            //                PercentFullSand[x, y + 1] += PercentFullSand[x, y] / emptycells2;

            //                //if (debug8) printf("  E NOTFULL MOVEDUP\n");
            //                //if (debug8) printf("  PFR up: %f\n", PercentFullRock[x + 1][y]);
            //                //if (debug8a && PercentFullSand[x + 1][y] < 0.0)
            //                //    printf("PFS went Negative in OopsI'mEmpty x+1: %d y:%d %f \n", x + 1, y, PercentFullSand[x + 1][y]);
            //                //if (debug8a && PercentFullSand[x + 1][y] > 1.0)
            //                //    printf("PFS went >1 in OopsI'mEmpty x+1: %d y:%d %f \n", x + 1, y, PercentFullSand[x + 1][y]);
            //            }

            //            if (x > 0 && PercentFullSand[x - 1, y] > 0.0)
            //            {
            //                PercentFullSand[x - 1, y] += PercentFullSand[x, y] / emptycells2;

            //                //if (debug8) printf("  E NOTFULL MOVEDLEFT\n");
            //                //if (debug8) printf("  PFR left: %f\n", PercentFullRock[x][y - 1]);
            //                //if (debug8a && PercentFullSand[x][y - 1] < 0.0)
            //                //    printf("PFS went Negative in OopsI'mEmpty...Bummer x: %d y-1:%d %f \n", x, y - 1, PercentFullSand[x][y - 1]);
            //                //if (debug8a && PercentFullSand[x][y - 1] > 1.0)
            //                //    printf("PFS went >1 in OopsI'mEmpty...Bummer x: %d y-1:%d %f \n", x, y - 1, PercentFullSand[x][y - 1]);
            //            }

            //            if (PercentFullSand[x + 1, y] > 0.0)
            //            {
            //                PercentFullSand[x + 1, y] += PercentFullSand[x, y] / emptycells2;

            //                //if (debug8) printf(" E NOTFULL MOVEDRIGHT\n");
            //                //if (debug8) printf("  PFR right: %f\n", PercentFullRock[x][y + 1]);
            //                //if (debug8a && PercentFullSand[x][y + 1] < 0.0)
            //                //    printf("PFS went Negative in OopsI'mEmpty...Bummer x: %d y+1:%d %f \n", x, y + 1, PercentFullSand[x][y + 1]);
            //                //if (debug8a && PercentFullSand[x][y - 1] > 1.0)
            //                //    printf("PFS went >1 in OopsI'mEmpty...Bummer x: %d y-1:%d %f \n", x, y - 1, PercentFullSand[x][y - 1]);
            //            }
            //        }
            //        //else
            //        //{
            //        //    printf("@@@ Didn't find anywhere to steal sand from!! x: %d  y: %d\n", x, y);                   
            //        //}

            //    }

            //    if ((PercentFullSand[x, y]) + (PercentFullRock[x, y]) < MaxFillCell)
            //    {
            //        AllBeach[x, y] = 0;
            //    }

            //    PercentFullSand[x, y] = 0.0;

            //    if (debug0 == 1 && PercentFullSand[58, 269] < 0.0)
            //    {
            //        StreamWriter DebugFile = new StreamWriter(DebugFilePath);
            //        DebugFile.Write("PercentFullSand(58,259) made underfull (" + PercentFullSand[58, 269] + ") after calling oops(" + x + ", " + y + ")\n");
            //        DebugFile.Close();
            //        //printf("^^^^^^(58,259) made underfull (%f) after calling oops(%d,%d)^^^^\n", PercentFullSand[58][269], x, y);
            //    }
            //}
        }
  

        void OopsImLandsliding()
        {

            int CellCount = 0;
            int xHolder;
            int s = 0;


            // Potentially a lot of problems in here, but see how it goes!

            int repeat; // want to loop through this process twice!
            int x, y, n, i;
            int ex, wy, en;
            double[] HeightDiff = new double[4];
            double[] LocalAngle = new double[4];
            double[] AmountStable = new double[4];
            double[] PercentAStable = new double[4];
            double[] Values = new double[4];
            double AStableTotal = 0;
            double HeightThresholdDry = 1.01;
            double HeightThresholdWet = 4;
            double AmountAvailable;
            int HighestIndex = 0;

            double WetCell;
            double WetCellT;
            double WetCellR;
            double WetCellB;
            double WetCellL;

            double[] Change = new double[4];
            double Count;

            //if (counter % 100 == 0)
            //{
            //    for (i = 1; i < TotalBeachCells; i++)
            //    {
            //        if (TElevationDomain[X[i], Y[i]] > maxDomainDepth + WaterLevel + WDThreshold + 1)
            //        {
            //            double change_value = TElevationDomain[X[i], Y[i]] - (maxDomainDepth + WaterLevel + WDThreshold + 1);

            //            SedimentChange[X[i], Y[i]] -= change_value;

            //            if (direction[i] == 1)
            //            {
            //                SedimentChange[X[i], Y[i] + 1] += change_value;
            //            }
            //            else if (direction[i] == 3)
            //            {
            //                SedimentChange[X[i] + 1, Y[i]] += change_value;
            //            }
            //            else if (direction[i] == 5)
            //            {
            //                SedimentChange[X[i], Y[i] - 1] += change_value;
            //            }
            //            else if (direction[i] == 7)
            //            {
            //                SedimentChange[X[i] - 1, Y[i]] += change_value;
            //            }
            //        }
            //    }
            //}
            


            if (counter % 10 == 0 /*|| FlasgLandslide == 1*/)
            {
                for (repeat = 0; repeat < 2; repeat++)
                {
                    for (x = 2; x < pbEnd - 2; x++)
                    {
                        for (y = 2; y < ymax - 2; y++)
                        {
                            //if (AboveWater[x, y] == 0 && InShadow_domain[x, y] == 1)
                            //{
                            //}
                            //else
                            //{
                                Count = 0;

                                // What are the values in the cells?
                                Values[0] = TElevationDomain[x, y + 1];       //Top                        
                                Values[1] = TElevationDomain[x + 1, y];       // Right
                                Values[2] = TElevationDomain[x, y - 1];        // Bottom
                                Values[3] = TElevationDomain[x - 1, y];        // left

                                // What is the HeightDiff between cell x and its neighbours?
                                for (n = 0; n < HeightDiff.Length - 1; n++)
                                {
                                    HeightDiff[n] = TElevationDomain[x, y] - Values[n];
                                }

                                // How much material is needed to make cells stable?
                                for (n = 0; n < HeightDiff.Length - 1; n++)
                                {
                                    // Done this so I don't get weird numbers if there is a higher neighbour.. this might cause other problems (est. too much available)
                                    if (HeightDiff[n] < 0)
                                    {
                                        HeightDiff[n] = 0;
                                    }

                                    AmountStable[n] = ((HeightDiff[n] - HeightThresholdDry) / 2);


                                    if (AmountStable[n] < 0)
                                    {
                                        AmountStable[n] = 0;
                                    }

                                    AStableTotal += AmountStable[n];
                                }


                                // Percentage of total material needed for each cell
                                for (n = 0; n < HeightDiff.Length - 1; n++)
                                {
                                    PercentAStable[n] = ((AmountStable[n] / AStableTotal) * 100);

                                    if (double.IsNaN(PercentAStable[n]) || HeightDiff[n] == 0)
                                    {
                                        PercentAStable[n] = 0;
                                    }
                                }

                                // How much material is avaialble to move?
                                HighestIndex = Array.IndexOf(HeightDiff, (HeightDiff.Max()));           //Using Height not values incase on is higher than x
                                AmountAvailable = HeightDiff[HighestIndex] / 2;


                                // Give each cell 50% of it's percentage of what's availabe - but be careful that its not more than it needs                      
                                for (n = 0; n < HeightDiff.Length - 1; n++)
                                {
                                    Change[n] = (((PercentAStable[n] / 100) * AmountAvailable) / 2);

                                    if (Change[n] > AmountStable[n])
                                    {
                                        Change[n] = AmountStable[n];
                                    }

                                    Count += Change[n];
                                }

                                SedimentChange[x, y] -= Count;             // Cell x

                                SedimentChange[x, y + 1] += (Change[0]);   // Top                        
                                SedimentChange[x + 1, y] += (Change[1]);   // Right
                                SedimentChange[x, y - 1] += (Change[2]);   // Bottom
                                SedimentChange[x - 1, y] += (Change[3]);   // left                         

                                AStableTotal = 0;
                                //}

                            //}
                        }
                        DepthElevation();
                    }
                }
                //FlagLandslide = 0;
            }
            //if (counter % 50 == 0)
            //{
            //    for (repeat = 0; repeat < 2; repeat++)
            //    {
            //        for (x = pbEnd - 2; x > 2; x--)
            //        {
            //            for (y = 2; y < ymax - 2; y++)
            //            {
            //                //if (AboveWater[x, y] == 0 && InShadow_domain[x, y] == 1)
            //                //{
            //                //}
            //                //else
            //                //{
            //                    Count = 0;

            //                    // What are the values in the cells?
            //                    Values[0] = TElevationDomain[x, y + 1];       //Top                        
            //                    Values[1] = TElevationDomain[x + 1, y];       // Right
            //                    Values[2] = TElevationDomain[x, y - 1];        // Bottom
            //                    Values[3] = TElevationDomain[x - 1, y];        // left

            //                    // What is the HeightDiff between cell x and its neighbours?
            //                    for (n = 0; n < HeightDiff.Length - 1; n++)
            //                    {
            //                        HeightDiff[n] = TElevationDomain[x, y] - Values[n];
            //                    }

            //                    // How much material is needed to make cells stable?
            //                    for (n = 0; n < HeightDiff.Length - 1; n++)
            //                    {
            //                        // Done this so I don't get weird numbers if there is a higher neighbour.. this might cause other problems (est. too much available)
            //                        if (HeightDiff[n] < 0)
            //                        {
            //                            HeightDiff[n] = 0;
            //                        }

            //                        AmountStable[n] = ((HeightDiff[n] - HeightThresholdDry) / 2);


            //                        if (AmountStable[n] < 0)
            //                        {
            //                            AmountStable[n] = 0;
            //                        }

            //                        AStableTotal += AmountStable[n];
            //                    }


            //                    // Percentage of total material needed for each cell
            //                    for (n = 0; n < HeightDiff.Length - 1; n++)
            //                    {
            //                        PercentAStable[n] = ((AmountStable[n] / AStableTotal) * 100);

            //                        if (double.IsNaN(PercentAStable[n]) || HeightDiff[n] == 0)
            //                        {
            //                            PercentAStable[n] = 0;
            //                        }
            //                    }

            //                    // How much material is avaialble to move?
            //                    HighestIndex = Array.IndexOf(HeightDiff, (HeightDiff.Max()));           //Using Height not values incase on is higher than x
            //                    AmountAvailable = HeightDiff[HighestIndex] / 2;


            //                    // Give each cell 50% of it's percentage of what's availabe - but be careful that its not more than it needs                      
            //                    for (n = 0; n < HeightDiff.Length - 1; n++)
            //                    {
            //                        Change[n] = (((PercentAStable[n] / 100) * AmountAvailable) / 2);

            //                        if (Change[n] > AmountStable[n])
            //                        {
            //                            Change[n] = AmountStable[n];
            //                        }

            //                        Count += Change[n];
            //                    }

            //                    SedimentChange[x, y] -= Count;             // Cell x

            //                    SedimentChange[x, y + 1] += (Change[0]);   // Top                        
            //                    SedimentChange[x + 1, y] += (Change[1]);   // Right
            //                    SedimentChange[x, y - 1] += (Change[2]);   // Bottom
            //                    SedimentChange[x - 1, y] += (Change[3]);   // left                         

            //                    AStableTotal = 0;
            //                    //}

            //                //}
            //            }
            //            DepthElevation();
            //        }
            //    }
            //}

            //// if XY cell is too full
            //if (counter % 1 == 0)
            //{
            //    for (int j = 0; j < TotalBeachCells; j++)
            //    {
            //        if (TElevationDomain[X[j], Y[j]] > TElevationDomain[X[j], Y[j] - 1])
            //        {
            //            double difference = (TElevationDomain[X[j], Y[j]] - TElevationDomain[X[j], Y[j] - 1]);

            //            SedimentChange[X[j], Y[j]] -= difference;

            //            int count = 0;

            //            if (AboveWater[X[j], Y[j] + 1] == 0)
            //            {
            //                count++;
            //            }
            //            if (AboveWater[X[j] + 1, Y[j]] == 0)
            //            {
            //                count++;
            //            }
            //            if (AboveWater[X[j], Y[j] - 1] == 0)
            //            {
            //                count++;
            //            }
            //            if (AboveWater[X[j] - 1, Y[j]] == 0)
            //            {
            //                count++;
            //            }

            //            difference = difference / count;

            //            if (AboveWater[X[j], Y[j] + 1] == 0)
            //            {
            //                SedimentChange[X[j], Y[j] + 1] -= difference;
            //            }
            //            if (AboveWater[X[j] + 1, Y[j]] == 0)
            //            {
            //                SedimentChange[X[j] + 1, Y[j]] -= difference;
            //            }
            //            if (AboveWater[X[j], Y[j] - 1] == 0)
            //            {
            //                SedimentChange[X[j], Y[j] - 1] -= difference;
            //            }
            //            if (AboveWater[X[j] - 1, Y[j]] == 0)
            //            {
            //                SedimentChange[X[j] - 1, Y[j]] -= difference;
            //            }
            //        }
            //    }
            //    DepthElevation();
            //}

            //// Sweep underwater
            //if (counter % 100 == 0)
            //{
            //    for (repeat = 0; repeat < 5; repeat++)
            //    {
            //        for (x = 2; x < pbEnd - 2; x++)
            //        {
            //            for (y = 2; y < ymax - 2; y++)
            //            {
            //                if (AboveWater[x, y] == 0 || ShorelineCell[x, y] == 1)
            //                {
            //                    Count = 0;

            //                    // What are the values in the cells?
            //                    Values[0] = TElevationDomain[x, y + 1];       //Top                        
            //                    Values[1] = TElevationDomain[x + 1, y];       // Right
            //                    Values[2] = TElevationDomain[x, y - 1];        // Bottom
            //                    Values[3] = TElevationDomain[x - 1, y];        // left

            //                    // What is the HeightDiff between cell x and its neighbours?
            //                    for (n = 0; n < HeightDiff.Length - 1; n++)
            //                    {
            //                        HeightDiff[n] = TElevationDomain[x, y] - Values[n];
            //                    }

            //                    // How much material is needed to make cells stable?
            //                    for (n = 0; n < HeightDiff.Length - 1; n++)
            //                    {
            //                        // Done this so I don't get weird numbers if there is a higher neighbour.. this might cause other problems (est. too much available)
            //                        if (HeightDiff[n] < 0)
            //                        {
            //                            HeightDiff[n] = 0;
            //                        }

            //                        AmountStable[n] = ((HeightDiff[n] - HeightThresholdDry) / 2);


            //                        if (AmountStable[n] < 0)
            //                        {
            //                            AmountStable[n] = 0;
            //                        }

            //                        AStableTotal += AmountStable[n];
            //                    }


            //                    // Percentage of total material needed for each cell
            //                    for (n = 0; n < HeightDiff.Length - 1; n++)
            //                    {
            //                        PercentAStable[n] = ((AmountStable[n] / AStableTotal) * 100);

            //                        if (double.IsNaN(PercentAStable[n]) || HeightDiff[n] == 0)
            //                        {
            //                            PercentAStable[n] = 0;
            //                        }
            //                    }

            //                    // How much material is avaialble to move?
            //                    HighestIndex = Array.IndexOf(HeightDiff, (HeightDiff.Max()));           //Using Height not values incase on is higher than x
            //                    AmountAvailable = HeightDiff[HighestIndex] / 2;


            //                    // Give each cell 50% of it's percentage of what's availabe - but be careful that its not more than it needs                      
            //                    for (n = 0; n < HeightDiff.Length - 1; n++)
            //                    {
            //                        Change[n] = (((PercentAStable[n] / 100) * AmountAvailable) / 2);

            //                        if (Change[n] > AmountStable[n])
            //                        {
            //                            Change[n] = AmountStable[n];
            //                        }

            //                        Count += Change[n];
            //                    }

            //                    SedimentChange[x, y] -= Count;             // Cell x

            //                    SedimentChange[x, y + 1] += (Change[0]);   // Top                        
            //                    SedimentChange[x + 1, y] += (Change[1]);   // Right
            //                    SedimentChange[x, y - 1] += (Change[2]);   // Bottom
            //                    SedimentChange[x - 1, y] += (Change[3]);   // left                         

            //                    AStableTotal = 0;
            //                }
            //            }
            //        }
            //        DepthElevation();
            //    }
            //}

            //if (counter % 1 == 0)
            //{
            //    for (x = 0; x < pbEnd - 1; x++)
            //    {
            //        for (y = 1; y < ymax - 1; y++)
            //        {
            //            if (TElevationDomain[x, y] >= TElevationDomain[x, y - 1])
            //                if (TElevationDomain[x, y] > TElevationDomain[x, y - 1] + 1)
            //                {
            //                    SedimentChange[x, y] -= (TElevationDomain[x, y] - TElevationDomain[x, y - 1]);
            //                    SedimentChange[x, y + 1] += (TElevationDomain[x, y] - TElevationDomain[x, y - 1]);
            //                }
            //        }
            //    }
            //    DepthElevation();
            //}

            //Array.Clear(Linear_Shoreline, 0, Linear_Shoreline.Length);

            //for (int xx = 0; xx < pbEnd; xx++)
            //{
            //    for (int yy = ymax - 1; yy > 0; yy--)
            //    {
            //        if (AboveWater[xx, yy] == 1)
            //        {
            //            Linear_Shoreline[xx, yy] = 1;
            //            break;
            //        }
            //        else
            //        {
            //            Linear_Shoreline[xx, yy] = 0;
            //        }
            //    }
            //}

            //if (counter % 365 == 0)
            //{
            //    for (x = 0; x < pbEnd - 1; x++)
            //    {
            //        for (y = 1; y < ymax - 1; y++)
            //        {
            //            if (Linear_Shoreline[x, y] == 1)
            //            {
            //                //if (TElevationDomain[x, y] >= TElevationDomain[x, y - 1])
            //                if (TElevationDomain[x, y] > TElevationDomain[x, y - 1])
            //                {
            //                    double change = (TElevationDomain[x, y] - TElevationDomain[x, y - 1]) + HeightThresholdDry;
            //                    SedimentChange[x, y] -= change;
            //                    SedimentChange[x, y + 1] += change;
            //                }
            //            }
            //        }
            //    }
            //    DepthElevation();
            //}


            //// If a cell is on it's own, bring it back to the coast     
            //if (counter % 1 == 0)
            //{
            //    for (x = 2; x < pbEnd - 2; x++)
            //    {
            //        for (y = 2; y < ymax - 2; y++)
            //        {
            //            // if a cell is on it's own
            //            if (AboveWater[x, y] == 1 &&
            //                AboveWater[x, y + 1] == 0 &&
            //                AboveWater[x + 1, y] == 0 &&
            //                AboveWater[x, y - 1] == 0 &&
            //                AboveWater[x - 1, y] == 0)
            //            {
            //                double Amount = AboveWater[x, y];                                                                                              // How much is in the cell
            //                double SurCAvg = ((TElevationDomain[x, y + 1] + TElevationDomain[x + 1, y] + TElevationDomain[x, y - 1] + TElevationDomain[x - 1, y]) / 4);            // Average value of surrounding cell
            //                double reduce = TElevationDomain[x, y] - SurCAvg;                                                                                    // How much to get rid of

            //                if (AboveWater[x - 2, y] == 1)
            //                {
            //                    SedimentChange[x - 1, y] += reduce;
            //                    SedimentChange[x, y] -= reduce;
            //                }
            //                else if (AboveWater[x + 2, y] == 1)
            //                {
            //                    SedimentChange[x + 1, y] += reduce;
            //                    SedimentChange[x, y] -= reduce;
            //                }
            //                else
            //                {
            //                    SedimentChange[x, y] -= reduce;
            //                    SedimentChange[x, y] += reduce / 5;
            //                    SedimentChange[x, y + 1] += reduce / 5;
            //                    SedimentChange[x + 1, y] += reduce / 5;
            //                    SedimentChange[x, y - 1] += reduce / 5;
            //                    SedimentChange[x - 1, y] += reduce / 5;
            //                }
            //            }
            //        }
            //    }
            //    DepthElevation();
            //}
        }

        void ShorelineLandslide()
        {
            int CellCount = 0;
            int xHolder;
            int s = 0;


            // Potentially a lot of problems in here, but see how it goes!

            int repeat; // want to loop through this process twice!
            int x, y, n, i;
            double[] HeightDiff = new double[4];
            double[] LocalAngle = new double[4];
            double[] AmountStable = new double[4];
            double[] PercentAStable = new double[4];
            double[] Values = new double[4];
            double AStableTotal = 0;
            double HeightThresholdDry = 1.01;
            double AmountAvailable;
            int HighestIndex = 0;

            double[] Change = new double[4];
            double Count;

            for (i = 1; i < TotalBeachCells - 1; i++)
            {
                Count = 0;
                // What are the values in the cells?
                Values[0] = TElevationDomain[X[i], Y[i] + 1];       //Top                        
                Values[1] = TElevationDomain[X[i] + 1, Y[i]];       // Right
                Values[2] = TElevationDomain[X[i], Y[i] - 1];        // Bottom
                Values[3] = TElevationDomain[X[i] - 1, Y[i]];        // left

                // What is the HeightDiff between cell x and its neighbours?
                for (n = 0; n < HeightDiff.Length - 1; n++)
                {
                    HeightDiff[n] = TElevationDomain[X[i], Y[i]] - Values[n];
                }

                // How much material is needed to make cells stable?
                for (n = 0; n < HeightDiff.Length - 1; n++)
                {
                    // Done this so I don't get weird numbers if there is a higher neighbour.. this might cause other problems (est. too much available)
                    if (HeightDiff[n] < 0)
                    {
                        HeightDiff[n] = 0;
                    }

                    AmountStable[n] = ((HeightDiff[n] - HeightThresholdDry) / 2);


                    if (AmountStable[n] < 0)
                    {
                        AmountStable[n] = 0;
                    }

                    AStableTotal += AmountStable[n];
                }


                // Percentage of total material needed for each cell
                for (n = 0; n < HeightDiff.Length - 1; n++)
                {
                    PercentAStable[n] = ((AmountStable[n] / AStableTotal) * 100);

                    if (double.IsNaN(PercentAStable[n]) || HeightDiff[n] == 0)
                    {
                        PercentAStable[n] = 0;
                    }
                }

                // How much material is avaialble to move?
                HighestIndex = Array.IndexOf(HeightDiff, (HeightDiff.Max()));           //Using Height not values incase on is higher than x
                AmountAvailable = HeightDiff[HighestIndex] / 2;


                // Give each cell 50% of it's percentage of what's availabe - but be careful that its not more than it needs                      
                for (n = 0; n < HeightDiff.Length - 1; n++)
                {
                    Change[n] = (((PercentAStable[n] / 100) * AmountAvailable) / 2);

                    if (Change[n] > AmountStable[n])
                    {
                        Change[n] = AmountStable[n];
                    }

                    Count += Change[n];
                }

                SedimentChange[X[i], Y[i]] -= Count;             // Cell x

                SedimentChange[X[i], Y[i] + 1] += (Change[0]);   // Top                        
                SedimentChange[X[i] + 1, Y[i]] += (Change[1]);   // Right
                SedimentChange[X[i], Y[i] - 1] += (Change[2]);   // Bottom
                SedimentChange[X[i] - 1, Y[i]] += (Change[3]);   // left                         

                AStableTotal = 0;
            }
            DepthElevation();        
        }



        void VolumeRecal()
        {
            // Using chnanged volume, recalculate vertical measurements
            int x, y;


            //StreamWriter VolChang_FILE = new StreamWriter("OUTPUT_FILES/Volchange_" + counter + ".out");

            //for (y = 0; y <= ymax - 1; y++)
            //{
            //    for (x = 0; x < pbEnd; x++)
            //    { 
            //        VolChang_FILE.Write(VolumeChange[x, y] + " ");
            //    }
            //    VolChang_FILE.Write(Environment.NewLine);
            //}
            //VolChang_FILE.Close();


            // DEBUGGING START
            if (counter == 365)
            {
                StreamWriter DEBUG_FILE_ENDVol = File.AppendText("OUTPUT_FILES/DEBUG_FILE_ENDVol.out");
                for (int s = ymax - 1; s >= 0; s--)
                {
                    for (int r = 0; r < pbEnd; r++)
                    {
                        DEBUG_FILE_ENDVol.Write(VolumeChange[r, s] + " ");
                    }
                    DEBUG_FILE_ENDVol.Write(Environment.NewLine);
                }
                DEBUG_FILE_ENDVol.Close();
            }
            // DEBUGGING END
            
            
            for (y = ymax - 1; y >= 0; y--)
            {
                for (x = 0; x < pbEnd; x++)
                {

                    ////if (VolumeChange[x, y] > 3)
                    ////{
                    ////    if (counter == 0)
                    ////    {
                    ////        StreamWriter VolChangeFile = new StreamWriter("OUTPUT_FILES/VolChangeExtra.out");
                    ////        VolChangeFile.Write(x + " " + y + " " + VolumeChange[x, y] + Environment.NewLine);
                    ////        VolChangeFile.Close();
                    ////    }
                    ////    else
                    ////    {
                    ////        StreamWriter VolChangeFile = File.AppendText("OUTPUT_FILES/VolChangeExtra.out");
                    ////        VolChangeFile.Write(x + " " + y + " " + VolumeChange[x, y] + Environment.NewLine);
                    ////        VolChangeFile.Close();
                    ////    }


                    ////    //VolumeChange[x, y] = 3;
                    ////}
                    ////if (VolumeChange[x, y] < -3)
                    ////{
                    ////    if (counter == 0)
                    ////    {
                    ////        StreamWriter VolChangeFile = new StreamWriter("OUTPUT_FILES/VolChangeExtra.out");
                    ////        VolChangeFile.Write(x + " " + y + " " + VolumeChange[x, y] + Environment.NewLine);
                    ////        VolChangeFile.Close();
                    ////    }
                    ////    else
                    ////    {
                    ////        StreamWriter VolChangeFile = File.AppendText("OUTPUT_FILES/VolChangeExtra.out");
                    ////        VolChangeFile.Write(x + " " + y + " " + VolumeChange[x, y] + Environment.NewLine);
                    ////        VolChangeFile.Close();
                    ////    }

                    ////    //VolumeChange[x, y] = -3;
                    ////}
                    ////else
                    ////{
                    //    Volume[x, y] += VolumeChange[x, y];
                    ////}

                    //if (Volume[x, y] < 0)
                    //{
                    //    Volume[x, y] = 0;
                    //}

                    //TElevationCS[x, y] = Volume[x, y] / (CellWidth * CellWidth);
                    //TElevationDomain[x, y] = TElevationCS[x, y] + DomainDepthCS[x, y];

                    //if (TElevationDomain[x, y] >= WaterLevel + maxDomainDepth + WDThreshold)      //WetDryThreshold)
                    //{
                    //    AboveWater[x, y] = 1;

                    //}
                    //else
                    //{
                    //    AboveWater[x, y] = 0;
                    //}

                    //if (VolumeChange[x, y] > 3)
                    //{
                    //    if (counter == 0)
                    //    {
                    //        StreamWriter VolChangeFile = new StreamWriter("OUTPUT_FILES/VolChangeExtra.out");
                    //        VolChangeFile.Write(x + " " + y + " " + VolumeChange[x, y] + Environment.NewLine);
                    //        VolChangeFile.Close();
                    //    }
                    //    else
                    //    {
                    //        StreamWriter VolChangeFile = File.AppendText("OUTPUT_FILES/VolChangeExtra.out");
                    //        VolChangeFile.Write(x + " " + y + " " + VolumeChange[x, y] + Environment.NewLine);
                    //        VolChangeFile.Close();
                    //    }




                    ///
                    /// Trying a new technique - 06/12/17
                    ///


                    //TElevationCS[x, y] += VolumeChange[x, y];


                    //if (TElevationCS[x, y] < 0)
                    //{
                    //    TElevationCS[x, y] = 0;
                    //}

                    
                    //TElevationDomain[x, y] = TElevationCS[x, y] + DomainDepthCS[x, y];
                    //Volume[x, y] = TElevationCS[x, y] * (CellWidth * CellWidth);

                    //if (TElevationDomain[x, y] >= WaterLevel + maxDomainDepth + WDThreshold)      //WetDryThreshold)
                    //{
                    //    AboveWater[x, y] = 1;

                    //}
                    //else
                    //{
                    //    AboveWater[x, y] = 0;
                    //}

                    ///
                    /// Trying a new technique - 06/12/17
                    ///


                    if(VolumeChange[x,y] < 0)
                    { }

                    VolumeChange[x, y] = VolumeChange[x, y] *(CellWidth * CellWidth);
                    Volume[x, y] += VolumeChange[x, y];

                    TElevationCS[x, y] = Volume[x, y] / (CellWidth * CellWidth);
                    TElevationDomain[x, y] = TElevationCS[x, y] + DomainDepthCS[x, y];

                    if (TElevationDomain[x, y] >= WaterLevel + maxDomainDepth + WDThreshold)      //WetDryThreshold)
                    {
                        AboveWater[x, y] = 1;

                    }
                    else
                    {
                        AboveWater[x, y] = 0;
                    }
                }
            }

            Array.Clear(VolumeChange,0,VolumeChange.Length);
        }

        void DepthElevation()

        {
            // Recalculate arrays using depths and elevation etc after all material has moved during each iteration
            int x, y;

            //StreamWriter SedChange = new StreamWriter ("OUTPUT_FILES/sedchange.out");

            for (y = ymax - 1; y >= 0; y--)
            {
                for (x = 0; x < pbEnd; x++)
                {
                    TElevationCS[x, y] += SedimentChange[x, y];

                    // Not thinking about eroding the bed etc
                    if (TElevationCS[x, y] < 0)
                    {
                        TElevationCS[x, y] = 0;
                    }

                    TElevationDomain[x, y] = TElevationCS[x, y] + DomainDepthCS[x, y];
                    Volume[x, y] = TElevationCS[x, y] * (CellWidth * CellWidth);

                    if (TElevationDomain[x, y] >= WaterLevel + maxDomainDepth + WDThreshold)        //WetDryThreshold)
                    {
                        AboveWater[x, y] = 1;

                    }
                    else
                    {
                        AboveWater[x, y] = 0;
                    }

                    //SedChange.Write(SedimentChange[x, y] + " ");
                }
                //SedChange.Write(Environment.NewLine);
            }

            //SedChange.Close();
            Array.Clear(SedimentChange, 0, SedimentChange.Length);
        }



        // Calculate sediment transport
        void DetermineAngles()
        {
            //  Function to determine beach angles for all beach cells from left to right       
            //  By convention, the ShorelineAngle will apply to current cell and right neighbor 
            //  This function will determine global arrays: ShorelineAngle[], UpWind[], SurroundingAngle[]              
            //  This function will use but not affect the following arrays and values: X[], Y[], PercentFull[][], AllBeach[][], WaveAngle           
            //  ADA Revised underside, SurroundingAngle 6/03                    
            //  ADA Rerevised, 3/04             

            int i, j, k;

            // Compute ShorelineAngle[]
            // Not equal to TotalBeachCells because angle between cell and rt neighbor

            for (i = 1; i < TotalBeachCells - 1; i++)
            {
                if (X[i] > X[i + 1])
                // On bottom side of Spit (assuming we must be if going right)
                {
                    ShorelineAngle[i] = pi - Math.Atan((Y[i + 1] - (AboveWater[X[i + 1], Y[i + 1]])) - (Y[i] - (AboveWater[X[i], Y[i]])));

                    if (ShorelineAngle[i] > pi)
                    {
                        ShorelineAngle[i] -= 2.0 * pi;
                    }
                }

                else if ((X[i] < X[i + 1]))
                {
                    ShorelineAngle[i] = Math.Atan((Y[i + 1] + (AboveWater[X[i + 1], Y[i + 1]])) - (Y[i] + (AboveWater[X[i], Y[i]])));
                }

                else if (X[i] == X[i + 1] && Y[i] > Y[i + 1])
                //  Shore up and down, on right side
                {
                    ShorelineAngle[i] = -pi / 2.0 + Math.Atan((X[i + 1] + (AboveWater[X[i + 1], Y[i + 1]])) - (X[i] + (AboveWater[X[i], Y[i]])));
                }

                else if (X[i] == X[i + 1] && Y[i] < Y[i + 1])
                // Shore up and down, on left side
                {
                    ShorelineAngle[i] = pi / 2.0 + Math.Atan((X[i + 1] + (AboveWater[X[i + 1], Y[i + 1]])) - (X[i] + (AboveWater[X[i], Y[i]])));
                }
            }

            for (k = 1; k < TotalBeachCells; k++)
            {
                // Compute SurroundingAngle array
                // Averaging doesn't work on bottom of spits
                // Use trick that x is less if on bottom of spit - angles must be different signs as well

                if ((X[k - 1] - X[k + 1] == 2) && (copysign(ShorelineAngle[k - 1], ShorelineAngle[k]) != ShorelineAngle[k - 1]))
                {
                    SurroundingAngle[k] = (ShorelineAngle[k - 1] + ShorelineAngle[k]) / 2 + pi;

                    if (SurroundingAngle[k] > pi)
                    {
                        SurroundingAngle[k] -= 2.0 * pi;
                    }
                }

                else
                {
                    SurroundingAngle[k] = (ShorelineAngle[k - 1] + ShorelineAngle[k]) / 2;
                }
            }

            // Determine Upwind/downwind condition                  
            // Note - Surrounding angle is based upon left and right cell neighbors and is centered on cell, not on right boundary

            for (j = 1; j < TotalBeachCells; j++)
            {
                if (Math.Abs(WaveAngle - SurroundingAngle[j]) >= 42.0 / radtodeg)
                {
                    UpWind[j] = 'u';
                }
                else
                {
                    UpWind[j] = 'd';
                }
            }

            ShorelineAngle[0] = ShorelineAngle[1];
            SurroundingAngle[0] = SurroundingAngle[1];
            UpWind[0] = UpWind[1];

            ShorelineAngle[TotalBeachCells - 1] = ShorelineAngle[TotalBeachCells - 2];
            SurroundingAngle[TotalBeachCells - 1] = SurroundingAngle[TotalBeachCells - 2];
            UpWind[TotalBeachCells - 1] = UpWind[TotalBeachCells - 2];

        }

        void DetermineSedTransport()
        {
        //  Loop function to determine which neigbor/situation to use for sediment transport calcs  
        //  Once situation is determined, will use function SedTrans to determine actual transport  
        //  This function will call ( which will determine global array: VolumeAcrossBorder[]
        //  This function will use but not affect the following arrays and values: X[], Y[], InShadow[], UpWind[], ShorelineAngle[], PercentFullSand[][], AllBeach[][], WaveAngle                   

            int i;
            double ShoreAngleUsed = 0;
            int CalcCell;
            int Next,Last;
            int Correction;
            char UpWindLocal;
            char MaxTrans;
            int DoFlux;
            

            for (i = 1 ; i <= TotalBeachCells - 1 ; i++)
            {
                MaxTrans = 'n';

                //  Is littoral transport going left or right?

                if ((WaveAngle - ShorelineAngle[i]) > 0)
                {
                    // Transport going right, center on cell to left side of border  
                    // Next cell in positive direction, no correction term needed
                    // This actually shows material moving left!!!

                    CalcCell = i;
                    Next = 1;
                    Last = -1;
                    Correction = 0;
                    DirectionAcrossBorder[i] = 'r';
                }
                else
                {
                    //  Transport going left, center on cell to right side of border    
                    //  Next cell in negative direction, correction term needed         
                    CalcCell = i + 1;
                    Next = -1;
                    Last = 1;
                    Correction = -1;
                    DirectionAcrossBorder[i] = 'l';
                }

                if (InShadow[CalcCell] == 'n')
                {
                // Adjustment for maximum transport when passing through 45 degrees     
                // This adjustment is only made for moving from downwind to upwind conditions
                // purposefully done before shadow adjustment, only use maxtran when transition from dw to up not because of shadow             
                // keeping transition from uw to dw - does not seem to be big deal

                    if (((UpWind[CalcCell] == 'd') && (UpWind[CalcCell+Next] == 'u') && (InShadow[CalcCell + Next] == 'n')) ||
                        ((UpWind[CalcCell+Last] == 'u') && (UpWind[CalcCell] == 'd') && (InShadow[CalcCell+Last] == 'n')) )
                    {
                        MaxTrans = 'y';
                    }

                    // Upwind/Downwind adjustment Make sure sediment is put into shadows    
                    // If Next cell is in shadow, use UpWind condition              

                    DoFlux = 1;
                    UpWindLocal = UpWind[CalcCell];

                    if (InShadow[CalcCell+Next] == 'y')
                    {
                        UpWindLocal = 'u';
                    }

                    // If coming out of shadow, downwind should be used     
                    // HOWEVER - if high angle, will result in same flux in/out problem solution  - no flux for high angle waves 

                    if ((InShadow[CalcCell+Last] == 'y') &&(UpWindLocal == 'u'))
                    {
                        DoFlux = 0;
                    }

                    //  Use upwind or downwind shoreline angle for calcs

                    if (UpWindLocal == 'u')
                    {
                        ShoreAngleUsed = ShorelineAngle[CalcCell+Last+Correction];
                    }
                    else if (UpWindLocal == 'd')
                    {
                        ShoreAngleUsed = ShorelineAngle[CalcCell+Correction];
                    }


                    // !!! Do not do transport on underneath 'cause it gets all messed up
                    if ((Math.Abs(ShoreAngleUsed)) > pi/2.0)
                    {
                        DoFlux = 0;
                    }

                    // Send to SedTrans to calculate VolumeIn and VolumeOut

                    if (DoFlux == 1)
                    {
                        SedTrans(i, ShoreAngleUsed, MaxTrans);
                    }

                    //StreamWriter VolAc_File = File.AppendText("OUTPUT_FILES/VolAc_File.out");
                    //VolAc_File.Write(counter + " " + VolumeAcrossBorder[i] + Environment.NewLine);
                    //VolAc_File.Close();

                }           
            }
            DirectionAcrossBorder[0] = DirectionAcrossBorder[1];
            DirectionAcrossBorder[TotalBeachCells - 1] = DirectionAcrossBorder[TotalBeachCells - 2];
        }
        
        void SedTrans(int i, double ShoreAngle, char MaxT)
        {
            // This central function will calcualte the sediment transported from the cell i-1 to the cell at i, using the input ShoreAngle LMV
            // This function will caluclate and determine the global arrays: VolumeAcrossBorder[]
            // This function will use the global values defining the wave field:
            // WaveAngle, Period, OffShoreWvHt                              
            // Revised 6/02 - New iterative calc for refraction and breaking, parameters revised        


            // Coefficients - some of these are important

            double StartDepth = 3 * OffShoreWvHt;       // m, depth to begin refraction calcs (needs to be beyond breakers)
            double RefractStep = .2;                    // m, step size to iterate depth for refraction calcs           
            double KBreak = 0.4;                        // coefficient for wave breaking threshold              
            double rho = 1020;                          // kg/m3 - density of water and dissolved matter        

            // Variables

            double AngleDeep;               // rad, Angle of waves to shore at inner shelf  
            double Depth = StartDepth;      // m, water depth for current iteration
            
            double Angle;                   // rad, calculation angle           
            double CDeep;                   // m/s, phase velocity in deep water        
            double LDeep;                   // m, offhsore wavelength           
            double C;                       // m/s, current step phase velocity         
            double kh;                      // wavenumber times depth           
            double n;
            double WaveLength;              // m, current wavelength            
            double WvHeight;                // m, current wave height           
            

            // Primary assumption is that waves refract over shore-parallel contours            
            // New algorithm 6/02 iteratively takes wave onshore until they break, then computes Qs 
            // See notes 06/05/02                                       

            AngleDeep = WaveAngle - ShoreAngle;

            if (MaxT == 'y')
            {
                AngleDeep = pi / 4.0;
            }

            //  Don't do calculations if over 90 degrees, should be in shadow

            if (AngleDeep > 0.995 * pi / 2.0 || AngleDeep < -0.995 * pi / 2.0)
            {
                return;
            }

            else
            {
                // Calculate Deep Water Celerity & Length, Komar 5.11 c = gT / pi, L = CT   

                CDeep = g * Period / (2.0 * pi);
                LDeep = CDeep * Period;

                while (TRUE == 1)
                {
                    // non-iterative eqn for L, from Fenton & McKee

                    WaveLength = LDeep * Raise(Math.Tanh(Raise(Raise(2.0 * pi / Period, 2) * Depth / g, .75)), 2.0 / 3.0);
                    C = WaveLength / Period;

                    // Determine n = 1/2(1+2kh/sinh(kh)) Komar 5.21
                    // First Calculate kh = 2 pi Depth/L  from k = 2 pi/L       

                    kh = 2 * pi * Depth / WaveLength;
                    n = 0.5 * (1 + 2.0 * kh / Math.Sinh(2.0 * kh)); 

                    // Calculate angle, assuming shore parallel contours and no conv/div of rays

                    Angle = Math.Asin(C / CDeep * Math.Sin(AngleDeep));

                    Angle_1[i] = Angle;

                    // Determine Wave height from refract calcs - Komar 5.49

                    WvHeight = OffShoreWvHt * Raise(CDeep * Math.Cos(AngleDeep) / (C * 2.0 * n * Math.Cos(Angle)), 0.5);

                    if (WvHeight > Depth * KBreak || Depth <= RefractStep)
                    {
                        break;
                    }
                    else
                    {
                       Depth -= RefractStep;
                    }
                }


                // Now Determine Transport
                // eq. 9.6b (10.8) Komar, including assumption of sed density = 2650 kg/m3          
                // additional accuracy here will not improve an already suspect eqn for sed transport   
                // (especially with poorly constrained coefficients),                   
                // so no attempt made to make this a more perfect imperfection

                VolumeAcrossBorder[i] = (((Math.Abs(1.1 * rho * Raise(g, 3.0 / 2.0) * Raise(WvHeight, 2.5) * Math.Cos(Angle) * Math.Sin(Angle) * TimeStepValue)) /* (CellWidth/100)) / 2)*/));


                //if (counter == 0)
                //{
                //    StreamWriter SedTrans_FILE = File.AppendText("OUTPUT_FILES/SedTrans_FILE.out");
                //    SedTrans_FILE.Write(counter + " " + VolumeAcrossBorder[i] + Environment.NewLine);
                //    SedTrans_FILE.Close();
                //}

                if (i == 1)
                {
                    VolumeAcrossBorder[0] = VolumeAcrossBorder[1];
                }

                /// CM bit at the end trying to check scaling! Need to check this... won't make any difference at 100m cells.

                //VolumeIn/Out is now calculated  in AdjustShore

                //string DepthSedFile = "OUTPUT_FILES/DepthSedTrans.out";

                //if (counter == 0)
                //{
                //    StreamWriter DepthSedTrans = new StreamWriter(DepthSedFile);
                //    DepthSedTrans.WriteLine(counter + " " + X[i] + " " + Y[i] + VolumeAcrossBorder[i]);
                //    DepthSedTrans.Close();
                //}
                //else
                //{
                //    StreamWriter DepthSedTrans = File.AppendText(DepthSedFile);
                //    DepthSedTrans.WriteLine(counter + " " + X[i] + " " + Y[i] + VolumeAcrossBorder[i]);
                //    DepthSedTrans.Close();
                //}
                //string VolAcrss_File = "OUTPUT_FILES/VolAcrss.out";
                //StreamWriter VolAcross = File.AppendText(VolAcrss_File);
                //VolAcross.WriteLine(counter + " " + X[i] + " " + Y[i] + " " + VolumeAcrossBorder[i]);
                //VolAcross.Close();
            }
        }

        void FlowInCell()
        {
        // This function will determine if sediment transport into a cell is from right, from left, converging into the cell, or diverging out  */
        // Purpose is to address problems with insufficent sand, fix losing sand problem
        // Moves from left to right direction                       
        // This function will affect and determine the global arrays:  FlowThroughCell[]        
        // This function uses TotalBeachCells                               
        // Uses but does not affect the global arrays:  DirectionAcrossBorder[]             
    
            int i;
            double TotalPercentInBeaches = 0;


            for (i = 1; i <= TotalBeachCells; i++)
            {
                if ((DirectionAcrossBorder[i - 1] == 'r') && (DirectionAcrossBorder[i] == 'r'))
                {
                    // right
                    FlowThroughCell[i] = 'R';
                }
                else if ((DirectionAcrossBorder[i - 1] == 'r') && (DirectionAcrossBorder[i] == 'l'))
                {
                    // convergent
                    FlowThroughCell[i] = 'C';
                }
                else if ((DirectionAcrossBorder[i - 1] == 'l') && (DirectionAcrossBorder[i] == 'r'))
                {
                    // divergent
                    FlowThroughCell[i] = 'D'; 
                }
                else if ((DirectionAcrossBorder[i - 1] == 'l') && (DirectionAcrossBorder[i] == 'l'))
                {
                    // left
                    FlowThroughCell[i] = 'L';
                }
                
                //CM added
                else
                {
                }

                //Total Volumes in beaches!?
                //TotalPercentInBeaches += (PercentFullSand[X[i], Y[i]] + PercentFullRock[X[i], Y[i]]);

                TotalPercentInBeaches += TElevationCS[X[i],Y[i]];
            }

            if ((DirectionAcrossBorder[TotalBeachCells - 1] == 'r') && (DirectionAcrossBorder[0] == 'r'))
            {
                // right
                FlowThroughCell[0] = 'R';
            }
            else if ((DirectionAcrossBorder[TotalBeachCells - 1] == 'r') && (DirectionAcrossBorder[0] == 'l'))
            {
                // convergent
                FlowThroughCell[0] = 'C';
            }
            else if ((DirectionAcrossBorder[TotalBeachCells - 1] == 'l') && (DirectionAcrossBorder[0] == 'r'))
            {
                // divergent
                FlowThroughCell[0] = 'D';
            }
            else if ((DirectionAcrossBorder[TotalBeachCells - 1] == 'l') && (DirectionAcrossBorder[0] == 'l'))
            {
                // left
                FlowThroughCell[0] = 'L';
            }
            else
            {
                // right
                FlowThroughCell[0] = 'R';
            }
        }

        void FixFlow()
        {
            // Checks and distributes sediment in adjacent cells based on FlowThroughCell[]             
            // Sweeps left to right to check cells where DirectionAcrossBorder='r' (D to R, D to C, R to R, R to C) 
            // Sweeps right to left to check cells where DirectionAcrossBorder='l' (D to L, D to C, L to L, L to C) 
            // This function uses TotalBeachCells                                   
            // Uses but does not affect the global arrays: FlowThroughCell[], VolumeAcrossBorder[], PFS[][]     
            // reminder--VolumeAcrossBorder[] is always on right side of cell

            int i;
            int x, y;
            double AmountSand = 0;          // amount of sand availible for transport (includes amount in cell behind)

            ////StreamWriter DepthE = new StreamWriter("TEST_FILES/DepthE.dat");

            //for (i = 0; i <= TotalBeachCells - 1; i++)
            for (i = 0; i <= TotalBeachCells - 1; i++)
            {
                ActualVolumeAcross[i] = VolumeAcrossBorder[i];
            }
            // Divergent Cells - get the actual volumes across for left and right borders
            for (i = 1; i <= TotalBeachCells - 1; i++)
            {                
                // calculate effective depth 
                Depth = InitialDepth + ((Y[i] - InitBeach) * CellWidth * ShelfSlope);
                Distance = Depth / (ShorefaceSlope - ShelfSlope * Math.Cos(ShorelineAngle[i]));
                Yintercept = Y[i] + Distance * Math.Cos(ShorelineAngle[i]) / CellWidth;
                DepthEffective = (InitialDepth + ((Yintercept - InitBeach) * CellWidth * ShelfSlope));

                if (DepthEffective < DepthShoreface)
                {
                    DepthEffective = DepthShoreface;
                }

                // set the D's first - left and right border set
                if (FlowThroughCell[i] == 'D')
                {
                    // Flow from a Divergent cell (to a Convergent cell or a Right cell)
                    if (AboveWater[XBehind[i], YBehind[i]] == 1)
                    {
                        //if (PercentFullRock[X[i], Y[i]] == 0.0)
                        //{
                        //AmountSand = (PercentFullSand[X[i], Y[i]] + PercentFullSand[XBehind[i], YBehind[i]]) * CellWidth * CellWidth * DepthEffective; 

                        //AmountSand = Volume[X[i], Y[i]] + Volume[XBehind[i], YBehind[i]];
                        AmountSand = CellWidth * CellWidth * DepthEffective;

                        //}
                        //else
                        //{
                        //    AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth * DepthEffective;
                        //    AmountSand = (Volume[X[i], Y[i]]);
                        //}
                    }

                    else
                    // I don't know how much I have, just figure it out and give me some sand
                    {
                        //AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth * DepthEffective; 

                        //AmountSand = Volume[X[i], Y[i]];
                        AmountSand = CellWidth * CellWidth * DepthEffective;
                    }

                    if ((VolumeAcrossBorder[i - 1] + VolumeAcrossBorder[i]) <= AmountSand)
                    {
                        ActualVolumeAcross[i] = VolumeAcrossBorder[i];
                        ActualVolumeAcross[i - 1] = VolumeAcrossBorder[i - 1];
                    }
                    if ((VolumeAcrossBorder[i - 1] + VolumeAcrossBorder[i]) > AmountSand)
                    // divide up proportionally
                    {
                        ActualVolumeAcross[i] = ((VolumeAcrossBorder[i] / (VolumeAcrossBorder[i - 1] + VolumeAcrossBorder[i])) * AmountSand);
                        ActualVolumeAcross[i - 1] = ((VolumeAcrossBorder[i - 1] / (VolumeAcrossBorder[i - 1] + VolumeAcrossBorder[i])) * AmountSand);
                    }
                }
                //StreamWriter D_File = File.AppendText("OUTPUT_FILES/D.dat");
                //D_File.WriteLine(AmountSand);
                //D_File.Close();
            }

            // Right Cells - get the actual volumes across right borders for R cells
            for (i = 1; i <= TotalBeachCells - 1; i++)
            {
                // calculate effective depth
                Depth = InitialDepth + ((Y[i] - InitBeach) * CellWidth * ShelfSlope);
                Distance = Depth / (ShorefaceSlope - ShelfSlope * Math.Cos(ShorelineAngle[i]));
                Yintercept = Y[i] + Distance * Math.Cos(ShorelineAngle[i]) / CellWidth;
                DepthEffective = InitialDepth + ((Yintercept - InitBeach) * CellWidth * ShelfSlope);

                if (DepthEffective < DepthShoreface)
                {
                    DepthEffective = DepthShoreface;
                }

                // Flow from a Right cell (to a Right cell or a Convergent cell)
                if (FlowThroughCell[i] == 'R')
                {
                    if (AboveWater[XBehind[i], YBehind[i]] == 1)
                    {
                        //if (PercentFullRock[X[i], Y[i]] == 0.0)
                        //{
                        //AmountSand = (PercentFullSand[X[i], Y[i]] + PercentFullSand[XBehind[i], YBehind[i]]) * CellWidth * CellWidth * DepthEffective;

                        //AmountSand = Volume[X[i], Y[i]] + Volume[XBehind[i], YBehind[i]];
                        AmountSand = CellWidth * CellWidth * DepthEffective;

                        //}
                        //else
                        //{
                        //    //AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth  * DepthEffective;
                        //    AmountSand = (Volume[X[i], Y[i]]);
                        //}
                    }

                    else
                    // I don't know how much I have, just figure it out and give me some sand
                    {
                        //AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth * DepthEffective;

                        //AmountSand = Volume[X[i], Y[i]];
                        AmountSand = CellWidth * CellWidth * DepthEffective;
                    }

                    if ((ActualVolumeAcross[i - 1] + AmountSand) >= VolumeAcrossBorder[i])
                    {
                        ActualVolumeAcross[i] = VolumeAcrossBorder[i];
                    }
                    if ((ActualVolumeAcross[i - 1] + AmountSand) < VolumeAcrossBorder[i])
                    {
                        ActualVolumeAcross[i] = ActualVolumeAcross[i - 1] + AmountSand;
                    }
                }
                //StreamWriter R_File = File.AppendText("OUTPUT_FILES/R.dat");
                //R_File.WriteLine(AmountSand);
                //R_File.Close();
            }


            // Left Cells - get the volumes across left side of cell for L cells
            for (i = TotalBeachCells - 1; i >= 1; i--)
            {
                Depth = InitialDepth + ((Y[i] - InitBeach) * CellWidth * ShelfSlope);
                Distance = Depth / (ShorefaceSlope - ShelfSlope * Math.Cos(ShorelineAngle[i]));
                Yintercept = Y[i] + Distance * Math.Cos(ShorelineAngle[i]) / CellWidth;
                DepthEffective = InitialDepth + ((Yintercept - InitBeach) * CellWidth * ShelfSlope);

                if (DepthEffective < DepthShoreface)
                {
                    DepthEffective = DepthShoreface;
                }

                // Flow from a Left cell (to a Convergent cell or a Left cell)
                if (FlowThroughCell[i] == 'L')
                {
                    if (AboveWater[XBehind[i], YBehind[i]] == 1)
                    {
                        //if (PercentFullRock[X[i], Y[i]] == 0.0)
                        //{
                        //AmountSand = (PercentFullSand[X[i], Y[i]] + PercentFullSand[XBehind[i], YBehind[i]]) * CellWidth * CellWidth * DepthEffective; 

                        //AmountSand = Volume[X[i], Y[i]] + Volume[XBehind[i], YBehind[i]];
                        AmountSand = CellWidth * CellWidth * DepthEffective;

                        //}
                        //else
                        //{
                        //    //AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth * DepthEffective;
                        //    AmountSand = (Volume[X[i], Y[i]]);
                        //}
                    }
                    else
                    // I don't know how much I have, just figure it out and give me some sand
                    {
                        //AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth * DepthEffective;

                        //AmountSand = Volume[X[i], Y[i]];
                        AmountSand = CellWidth * CellWidth * DepthEffective;
                    }

                    if ((ActualVolumeAcross[i] + AmountSand) >= VolumeAcrossBorder[i - 1])
                    {
                        ActualVolumeAcross[i - 1] = VolumeAcrossBorder[i - 1];
                    }
                    if ((ActualVolumeAcross[i] + AmountSand) < VolumeAcrossBorder[i - 1])
                    {
                        ActualVolumeAcross[i - 1] = ActualVolumeAcross[i] + AmountSand;
                    }
                }
                //StreamWriter L_File = File.AppendText("OUTPUT_FILES/L.dat");
                //L_File.WriteLine(AmountSand);
                //L_File.Close();
            }

            ActualVolumeAcross[0] = VolumeAcrossBorder[1];


            //////StreamWriter DepthE = new StreamWriter("TEST_FILES/DepthE.dat");

            ////for (i = 0; i <= TotalBeachCells - 1; i++)
            ////{
            ////    ActualVolumeAcross[i] = VolumeAcrossBorder[i];
            ////}

            //// Divergent Cells - get the actual volumes across for left and right borders
            //for (i = 0; i <= TotalBeachCells - 1; i++)
            //{
            //    //// calculate effective depth 
            //    //Depth = InitialDepth + ((Y[i] - InitBeach) * CellWidth * ShelfSlope);
            //    //Distance = Depth / (ShorefaceSlope - ShelfSlope * Math.Cos(ShorelineAngle[i]));
            //    //Yintercept = Y[i] + Distance * Math.Cos(ShorelineAngle[i]) / CellWidth;
            //    //DepthEffective = (InitialDepth + ((Yintercept - InitBeach) * CellWidth * ShelfSlope));

            //    //if (DepthEffective < DepthShoreface)
            //    //{
            //    //    DepthEffective = DepthShoreface;
            //    //}

            //    // set the D's first - left and right border set
            //    if (FlowThroughCell[i] == 'D')
            //    {
            //        // Flow from a Divergent cell (to a Convergent cell or a Right cell)
            //        if (AboveWater[XBehind[i], YBehind[i]] == 1)
            //        {
            //            //if (PercentFullRock[X[i], Y[i]] == 0.0)
            //            //{
            //            //AmountSand = (PercentFullSand[X[i], Y[i]] + PercentFullSand[XBehind[i], YBehind[i]]) * CellWidth * CellWidth * DepthEffective; 

            //            //A   AmountSand = Volume[X[i], Y[i]] + Volume[XBehind[i], YBehind[i]];
            //            AmountSand = (((CellWidth * CellWidth) * MaxDist) + ((Elevation[X[i], Y[i]] - WaterLevel) * (CellWidth * CellWidth))) + 
            //                         (((CellWidth * CellWidth) * MaxDist) + ((Elevation[XBehind[i], YBehind[i]] - WaterLevel) * (CellWidth * CellWidth)));

            //                                                                                                                                         //}
            //            //else
            //            //{
            //            //    AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth * DepthEffective;
            //            //    AmountSand = (Volume[X[i], Y[i]]);
            //            //}
            //        }

            //        else
            //        // I don't know how much I have, just figure it out and give me some sand
            //        {
            //            //AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth * DepthEffective; 

            //            //A   AmountSand = Volume[X[i], Y[i]];
            //            AmountSand = (((CellWidth * CellWidth) * MaxDist) + ((Elevation[X[i], Y[i]] - WaterLevel) * (CellWidth * CellWidth)));
            //        }

            //        if ((VolumeAcrossBorder[i - 1] + VolumeAcrossBorder[i]) <= AmountSand)
            //        {
            //            ActualVolumeAcross[i] = VolumeAcrossBorder[i];
            //            ActualVolumeAcross[i - 1] = VolumeAcrossBorder[i - 1];
            //        }
            //        if ((VolumeAcrossBorder[i - 1] + VolumeAcrossBorder[i]) > AmountSand)
            //        // divide up proportionally
            //        {
            //            ActualVolumeAcross[i] = ((VolumeAcrossBorder[i] / (VolumeAcrossBorder[i - 1] + VolumeAcrossBorder[i])) * AmountSand);
            //            ActualVolumeAcross[i - 1] = ((VolumeAcrossBorder[i - 1] / (VolumeAcrossBorder[i - 1] + VolumeAcrossBorder[i])) * AmountSand);
            //        }
            //    }
            //    //StreamWriter SandAmountFile;
            //    //SandAmountFile = File.AppendText("OUTPUT_FILES/SandAmount_File.dat");
            //    //SandAmountFile.WriteLine(counter + " " + i + " " + FlowThroughCell[i] + " " + AmountSand);
            //    //SandAmountFile.Close();


            //    // Flow from a Right cell (to a Right cell or a Convergent cell)
            //    if (FlowThroughCell[i] == 'R')
            //    {
            //        if (AboveWater[XBehind[i], YBehind[i]] == 1)
            //        {
            //            //if (PercentFullRock[X[i], Y[i]] == 0.0)
            //            //{
            //            //AmountSand = (PercentFullSand[X[i], Y[i]] + PercentFullSand[XBehind[i], YBehind[i]]) * CellWidth * CellWidth * DepthEffective;

            //            //A  AmountSand = Volume[X[i], Y[i]] + Volume[XBehind[i], YBehind[i]];

            //            AmountSand = (((CellWidth * CellWidth) * MaxDist) + ((Elevation[X[i], Y[i]] - WaterLevel) * (CellWidth * CellWidth))) +
            //                         (((CellWidth * CellWidth) * MaxDist) + ((Elevation[XBehind[i], YBehind[i]] - WaterLevel) * (CellWidth * CellWidth)));

            //            //}
            //            //else
            //            //{
            //            //    //AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth  * DepthEffective;
            //            //    AmountSand = (Volume[X[i], Y[i]]);
            //            //}
            //        }

            //        else
            //        // I don't know how much I have, just figure it out and give me some sand
            //        {
            //            //AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth * DepthEffective;

            //            //A  AmountSand = Volume[X[i], Y[i]];

            //            AmountSand = (((CellWidth * CellWidth) * MaxDist) + ((Elevation[X[i], Y[i]] - WaterLevel) * (CellWidth * CellWidth)));
            //        }

            //        if ((ActualVolumeAcross[i - 1] + AmountSand) >= VolumeAcrossBorder[i])
            //        {
            //            ActualVolumeAcross[i] = VolumeAcrossBorder[i];
            //        }
            //        if ((ActualVolumeAcross[i - 1] + AmountSand) < VolumeAcrossBorder[i])
            //        {
            //            ActualVolumeAcross[i] = ActualVolumeAcross[i - 1] + AmountSand;
            //        }
            //    }
            //    //StreamWriter SandAmountFile;
            //    //SandAmountFile = File.AppendText("OUTPUT_FILES/SandAmount_File.dat");
            //    //SandAmountFile.WriteLine(counter + " " + i + " " + FlowThroughCell[i] + " " + AmountSand);
            //    //SandAmountFile.Close();


            //    // Flow from a Left cell (to a Convergent cell or a Left cell)
            //    if (FlowThroughCell[i] == 'L')
            //    {
            //        if (AboveWater[XBehind[i], YBehind[i]] == 1)
            //        {
            //            //if (PercentFullRock[X[i], Y[i]] == 0.0)
            //            //{
            //            //AmountSand = (PercentFullSand[X[i], Y[i]] + PercentFullSand[XBehind[i], YBehind[i]]) * CellWidth * CellWidth * DepthEffective; 

            //            //A     AmountSand = Volume[X[i], Y[i]] + Volume[XBehind[i], YBehind[i]];

            //            AmountSand = (((CellWidth * CellWidth) * MaxDist) + ((Elevation[X[i], Y[i]] - WaterLevel) * (CellWidth * CellWidth))) +
            //                         (((CellWidth * CellWidth) * MaxDist) + ((Elevation[XBehind[i], YBehind[i]] - WaterLevel) * (CellWidth * CellWidth)));

            //            //}
            //            //else
            //            //{
            //            //    //AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth * DepthEffective;
            //            //    AmountSand = (Volume[X[i], Y[i]]);
            //            //}
            //        }
            //        else
            //        // I don't know how much I have, just figure it out and give me some sand
            //        {
            //            //AmountSand = (PercentFullSand[X[i], Y[i]]) * CellWidth * CellWidth * DepthEffective;

            //            //A     AmountSand = Volume[X[i], Y[i]];

            //            AmountSand = (((CellWidth * CellWidth) * MaxDist) + ((Elevation[X[i], Y[i]] - WaterLevel) * (CellWidth * CellWidth)));
            //        }

            //        if ((ActualVolumeAcross[i] + AmountSand) >= VolumeAcrossBorder[i - 1])
            //        {
            //            ActualVolumeAcross[i - 1] = VolumeAcrossBorder[i - 1];
            //        }
            //        if ((ActualVolumeAcross[i] + AmountSand) < VolumeAcrossBorder[i - 1])
            //        {
            //            ActualVolumeAcross[i - 1] = ActualVolumeAcross[i] + AmountSand;
            //        }
            //    }

            //    //StreamWriter AmSand = File.AppendText("OUTPUT_FILES/AmSand2.out");
            //    //AmSand.Write(X[i] + " " + Y[i] + " " + counter + " " + AmountSand + Environment.NewLine);
            //    //AmSand.Close();




            //if (counter == 0 || counter % 365 == 0)
            //{
            //    StreamWriter VolumeAcrossBorder_File = File.AppendText("OUTPUT_FILES/VolumeAcrossBorder.out");
            //    VolumeAcrossBorder_File.Write(Environment.NewLine);
            //    VolumeAcrossBorder_File.Write(counter + " " + VolumeAcrossBorder[i] + Environment.NewLine);
            //    VolumeAcrossBorder_File.Close();

            //    StreamWriter ActualVolumeAcross_File = File.AppendText("OUTPUT_FILES/ActualVolumeAcross.out");
            //    ActualVolumeAcross_File.Write(Environment.NewLine);
            //    ActualVolumeAcross_File.Write(counter + " " + ActualVolumeAcross[i] + Environment.NewLine);
            //    ActualVolumeAcross_File.Close();
            //}


            //StreamWriter AmountS_File = File.AppendText("OUTPUT_FILES/AmountS_FILE.out");
            //AmountS_File.Write(AmountSand + Environment.NewLine);
            //AmountS_File.Close();


            //}

        }
            
        

        
        void TransportSedimentSweep()
        {
            // Sweep through cells to place transported sediment
            // Call function AdjustShore() to move sediment.            
            // If cell full or overempty, call OopsImFull or OopsImEmpty()      
            // This function doesn't change any values, but the functions it calls do   
            // Uses but doesn't change:  X[], Y[], PercentFullSand[]        
            // sweepsign added to ensure that direction of actuating changes does not  
            // produce unwanted artifacts (e.g. make sure symmetrical       
       
            int i,ii,sweepsign;

            if (RandZeroToOne() * 2 > 1)
            {
                sweepsign = 1;
            }
            else
            {
                sweepsign = 0;
            }

            for (i = 0; i <= TotalBeachCells - 1; i++)
            {
                if (sweepsign == 1)
                {
                    ii = i;
                }
                else
                {
                    ii = TotalBeachCells - 1 - i;
                }



                AdjustShore(ii);
                //VolumeRecal();
                ErodeTheBeach(ii);
            }
        }


        void AdjustShore(int i)
        {
            // Complete mass balance for incoming and ougoing sediment          
            // This function will change the global data array PercentFullSand[][]      
            // Uses but does not adjust arrays: X[], Y[], ShorelineAngle[], ActualVolumeAcross  LMV     
            // Uses global variables: ShelfSlope, CellWidth, ShorefaceSlope, InitialDepth   

            //FIND EFFECTIVE DEPTH, Deff, HERE                      
            //Deff = FROM SOLUTION TO:                          
            //A*Distance^n = D(X) - OverallSlope*cos(ShorelineAngle[X][Y])*Distance 
            //Where Distance is from shore, perpendicular to ShorelineAngle;        
            //Brad's stuff not being used right now (linear slope for now) :        
            //Xintercept = X + Distance*cos(ShorelineAngle), and n = 2/3.       
            //THEN Deff = D(Xintercept);                        
            //FIND "A" FROM DEPTH OF 10METERS AT ABOUT 1000METERS.          
            //FOR NOW, USE n = 1:

            //// DEBUGGING START
            //if (counter == 365 &&((i == 88) || (i == 89) || (i == 90) || (i == 91) || (i == 92) || (i == 93) || (i == 94) || (i == 95) || (i == 96) || (i == 97) || (i == 98) || (i == 99) || (i == 100)))
            //{
            //    Array.Clear(VolumeChange, 0, VolumeChange.Length);
            //}
            //// DEBUGGIN END
            
            double DeltaArea;       // Holds change in area for cell (m^2)

            if (i == 0)
            {
                //if (FlowThroughCell[i] == 'L')
                //{
                //    VolumeIn[i] = ActualVolumeAcross[i];
                //    VolumeOut[i] = ActualVolumeAcross[TotalBeachCells - 1];
                //}
                //else if (FlowThroughCell[i] == 'C')
                //{
                //    VolumeIn[i] = ActualVolumeAcross[i];
                //    VolumeOut[i] = -ActualVolumeAcross[TotalBeachCells - 1];
                //}
                //else if (FlowThroughCell[i] == 'D')
                //{
                //    VolumeIn[i] = -ActualVolumeAcross[TotalBeachCells - 1];
                //    VolumeOut[i] = ActualVolumeAcross[i];
                //}
                //else if (FlowThroughCell[i] == 'R')
                //{
                //    VolumeIn[i] = ActualVolumeAcross[TotalBeachCells - 1];
                //    VolumeOut[i] = ActualVolumeAcross[i];
                //}
                //else
                //{
                //}
            }
            else
            {
                if (FlowThroughCell[i] == 'L')
                {
                    VolumeIn[i] = ActualVolumeAcross[i];
                    VolumeOut[i] = ActualVolumeAcross[i - 1];
                }
                else if (FlowThroughCell[i] == 'C')
                {
                    VolumeIn[i] = ActualVolumeAcross[i];
                    VolumeOut[i] = -ActualVolumeAcross[i - 1];
                }
                else if (FlowThroughCell[i] == 'D')
                {
                    VolumeIn[i] = -ActualVolumeAcross[i - 1];
                    VolumeOut[i] = ActualVolumeAcross[i];
                }
                else if (FlowThroughCell[i] == 'R')
                {
                    VolumeIn[i] = ActualVolumeAcross[i - 1];
                    VolumeOut[i] = ActualVolumeAcross[i];
                }
                else
                {
                    if (counter == 0)
                    {
                        FlowZeroCount = 0;
                    }
                    else if (counter == 1)
                    {
                        FlowZeroCount++;
                    }
                }
            }


            DeltaArea = ((VolumeIn[i] - VolumeOut[i]) / (CellWidth * CellWidth));

            VolumeChange[X[i], Y[i]] += DeltaArea;

            // Save results data
            if (counter % Resuldata_freq == 0 && i == pbEnd - 2)
            {
                string filelocation_results;
                if (autorestart == 1)
                {
                    Directory.CreateDirectory("OUTPUT_FILES/Run_" + Restart_count + "/Results");
                    filelocation_results = "OUTPUT_FILES/Run_" + Restart_count + "/Results/";
                }
                else
                {
                    Directory.CreateDirectory("OUTPUT_FILES/Results");
                    filelocation_results = "OUTPUT_FILES/Results/";
                }

                if (counter == 0)
                {
                    StreamWriter Delta_Area = new StreamWriter(filelocation_results + "DeltaArea.out");
                    Delta_Area.WriteLine(counter + " " + i + " " + DeltaArea + " Counter i DeltaArea");
                    Delta_Area.Close();
                }
                else
                {
                    StreamWriter Delta_Area = File.AppendText(filelocation_results + "DeltaArea.out");
                    Delta_Area.WriteLine(counter + " " + i + " " + DeltaArea);
                    Delta_Area.Close();
                }
            }


            //// DEBUGGING START
            //if (counter == 365 && ((i == 88) || (i == 89) || (i == 90) || (i == 91) || (i == 92) || (i == 93) || (i == 94) || (i == 95) || (i == 96) || (i == 97) || (i == 98) || (i == 99) || (i == 100)))
            //{
            //    StreamWriter DEBUG_FILE_DELTA = File.AppendText("OUTPUT_FILES/DEBUG_FILE_DELTA_" + i + ".out");
            //    DEBUG_FILE_DELTA.Write(counter + " " + i + " " + X[i] + " " + Y[i] + " " + DeltaArea + " " + VolumeIn[i] + " " + VolumeOut[i] + " " + VolumeAcrossBorder[i] + " " + ActualVolumeAcross[i] + Environment.NewLine);
            //    DEBUG_FILE_DELTA.Close();
            //}
            //// DEBUGGING END


            ////if (DeltaArea > 0)
            ////{
            ////    VolumeChange[X[i], Y[i] + 1] += DeltaArea;
            ////}
            ////else
            ////{
            ////    VolumeChange[X[i], Y[i]] += DeltaArea;
            ////}


            ////int a = 0;

            ////double TotalDelta = Math.Abs(DeltaArea);
            ////double DeltaChange = TotalDelta / 10;

            ////if (DeltaArea < 0)
            ////{
            ////    while (TotalDelta > 0)
            ////    {
            ////        if (DeltaChange < TotalDelta)
            ////        {
            ////            VolumeChange[X[i], Y[i] + a] -= TotalDelta;
            ////            a++;

            ////            TotalDelta = 0;
            ////            DeltaChange = 0;
            ////        }
            ////        else
            ////        {
            ////            VolumeChange[X[i], Y[i] + a] -= DeltaChange;
            ////            a++;
            ////        }

            ////        TotalDelta -= DeltaChange;
            ////    }
            ////}
            ////else if (DeltaArea > 0)
            ////{
            ////    while (TotalDelta > 0)
            ////    {
            ////        if (DeltaChange < TotalDelta)
            ////        {
            ////            a++;
            ////            VolumeChange[X[i], Y[i] + a] += TotalDelta;

            ////            TotalDelta = 0;
            ////            DeltaChange = 0;
            ////        }
            ////        else
            ////        {
            ////            a++;
            ////            VolumeChange[X[i], Y[i] + a] += DeltaArea;
            ////        }

            ////        TotalDelta -= DeltaChange;
            ////    }
            ////}



            ////_____________________________//



            ////StreamWriter delta = File.AppendText("OUTPUT_FILES/delta.out");
            ////delta.Write(counter + " " + DeltaArea + Environment.NewLine);
            ////delta.Close();

            ///////
            /////// PRINT FILES
            ///////

            ////if (counter >= 10220)
            ////{
            //    //if (X[i] == 800 && hit == 0)
            //    //{
            //        //StreamWriter SandOut_File_s = File.AppendText("OUTPUT_FILES/SandOut_start.out");
            //        //SandOut_File_s.Write(counter + " " + DirectionAcrossBorder[i] + " " + X[i] + " " + Y[i] + " " + (VolumeIn[i] / (CellWidth * CellWidth)) + " " + (VolumeOut[i] / (CellWidth * CellWidth)) + " " + DeltaArea + " " + VolumeAcrossBorder[i] + " " + ActualVolumeAcross[i] + Environment.NewLine);
            //        //SandOut_File_s.Close();

            //        //hit = 1;
            //    //}
            ////}


            ///////
            /////// Sinks
            ///////

            ////if (HaveSinks == 1)
            ////{
            ////    for (int Sx = 0; Sx < SinkX.Length; Sx++)
            ////    {
            ////        if (X[i] == SinkX[Sx])
            ////        {
            ////            DeltaArea = 0;
            ////        }
            ////    }
            ////}


            //int CellCount = 0;
            //double firstDeltaArea;
            //double A2;                                                                                          // End Amount
            //double P2;                                                                                          // Start Amount
            //double t2;
            //double A3;                                                                                          // End Amount
            //double P3;                                                                                          // Start Amount
            //double t3;                                                                                          // time
            //double decayRate1;

            //double averageChange = 100;
            //int shortShoreface = 5;
            //int sidewaysLimit = 5;

            /////
            ///// If there is material to move...
            /////

            //double firstpercent = 0.01;
            //double UPpercent = 0.01;
            //double LRPercent = UPpercent/2;

            //if (DeltaArea != 0)
            //{
            //    ///
            //    /// Delta Area > 0
            //    ///
            //    if (DeltaArea > 0)
            //    {
            //        firstDeltaArea = ((DeltaArea * firstpercent));                // Give X% to the first cell

            //        if (numCells[i] <= 1)
            //        {
            //            numCells[i] = 2;
            //        }

            //        int jj = 0;

            //        if (AboveWater[X[i], Y[i]] == 1)
            //        {
            //            if (direction[i] == 1)
            //            {
            //                if (VolumeChange[X[i], Y[i] + 1] < averageChange && AboveWater[X[i], Y[i] + 1] == 0)
            //                {
            //                    VolumeChange[X[i], Y[i] + 1] += firstDeltaArea;
            //                }
            //            }
            //            //else if (direction[i] == 2)
            //            //{
            //            //    if (VolumeChange[X[i] + 1, Y[i] + 1] < averageChange && AboveWater[X[i] + 1, Y[i] + 1] == 0)
            //            //    {
            //            //        VolumeChange[X[i] + 1, Y[i] + 1] += firstDeltaArea;
            //            //    }
            //            //}
            //            else if (direction[i] == 3)
            //            {
            //                if (VolumeChange[X[i] + 1, Y[i]] < averageChange && AboveWater[X[i] + 1, Y[i]] == 0)
            //                {
            //                    VolumeChange[X[i] + 1, Y[i]] += firstDeltaArea;
            //                }
            //            }
            //            //else if (direction[i] == 4)
            //            //{
            //            //    if (VolumeChange[X[i] + 1, Y[i] - 1] < averageChange && AboveWater[X[i] + 1, Y[i] - 1] == 0)
            //            //    {
            //            //        VolumeChange[X[i] + 1, Y[i] - 1] += firstDeltaArea;
            //            //    }
            //            //}
            //            else if (direction[i] == 5)
            //            {
            //                if (VolumeChange[X[i], Y[i] - 1] < averageChange && AboveWater[X[i], Y[i] - 1] == 0)
            //                {
            //                    VolumeChange[X[i], Y[i] - 1] += firstDeltaArea;
            //                }
            //            }
            //            //else if (direction[i] == 6)
            //            //{
            //            //    if (VolumeChange[X[i] - 1, Y[i] - 1] < averageChange && AboveWater[X[i] - 1, Y[i] - 1] == 0)
            //            //    {
            //            //        VolumeChange[X[i] - 1, Y[i] - 1] += firstDeltaArea;
            //            //    }
            //            //}
            //            else if (direction[i] == 7)
            //            {
            //                if (VolumeChange[X[i] - 1, Y[i]] < averageChange && AboveWater[X[i] - 1, Y[i]] == 0)
            //                {
            //                    VolumeChange[X[i] - 1, Y[i]] += firstDeltaArea;
            //                }
            //            }
            //            //else if (direction[i] == 8)
            //            //{
            //            //    if (VolumeChange[X[i] - 1, Y[i] + 1] < averageChange && AboveWater[X[i] - 1, Y[i] + 1] == 0)
            //            //    {
            //            //        VolumeChange[X[i] - 1, Y[i] + 1] += firstDeltaArea;
            //            //    }
            //            //}
            //            numCells[i]--;
            //            jj = 2;
            //        }
            //        else
            //        {
            //            if (VolumeChange[X[i], Y[i]] < averageChange && AboveWater[X[i], Y[i]] == 0)
            //            {
            //                VolumeChange[X[i], Y[i]] += firstDeltaArea;
            //            }
            //            //numCells[i]--;
            //            jj = 1;
            //        }


            //        int xHolder;
            //        int s = jj;

            //        double extraDeltaArea = DeltaArea - firstDeltaArea;         // How much material do we have?
            //        double totalDeltaArea = DeltaArea - firstDeltaArea;         // Keep tracks of little bits that are left.
            //        double A = DeltaArea - firstDeltaArea;                      // End Amount
            //        double P = 1;                                               // Start Amount
            //        double t;

            //        //if (numCells[i] < shortShoreface)
            //        //{
            //        //    t = MaxDist - jj;                                     // time
            //        //}
            //        //else
            //        //{
            //            t = numCells[i] - jj;
            //        //}

            //        double decayRate = firstDeltaArea * UPpercent;     // r, decay rate
            //        double previousDA = firstDeltaArea;


            //        //if (direction[i] == 1)  // Up
            //        //{
            //        //    for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
            //        //    {
            //        //        extraDeltaArea = previousDA - decayRate;

            //        //        if (Y[i] + j >= ymax)
            //        //        {
            //        //            lost += totalDeltaArea;
            //        //            totalDeltaArea = 0;
            //        //        }
            //        //        else if (AboveWater[X[i], Y[i] + j] == 0 && VolumeChange[X[i], Y[i] + j] < averageChange)
            //        //        {
            //        //            if (totalDeltaArea < extraDeltaArea)
            //        //            {
            //        //                VolumeChange[X[i], Y[i] + j] += totalDeltaArea;
            //        //                totalDeltaArea = 0;
            //        //                extraDeltaArea = 0;
            //        //            }
            //        //            else
            //        //            {
            //        //                VolumeChange[X[i], Y[i] + j] += extraDeltaArea;
            //        //            }
            //        //        }
            //        //        totalDeltaArea -= extraDeltaArea;
            //        //        previousDA = extraDeltaArea;
            //        //    }
            //        //}

            //        if (direction[i] == 1)  // Up
            //        {
            //            xHolder = X[i];

            //            for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
            //            {

            //                extraDeltaArea = previousDA - decayRate;


            //                if (Y[i] + j >= ymax)
            //                {
            //                    lost += totalDeltaArea;
            //                    totalDeltaArea = 0;
            //                }
            //                else if (AboveWater[xHolder, Y[i] + j] == 0 && VolumeChange[xHolder, Y[i] + j] < averageChange)
            //                {
            //                    //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                    if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                    {
            //                        VolumeChange[xHolder, Y[i] + j] += totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                        extraDeltaArea = 0;
            //                    }
            //                    else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                    {
            //                        VolumeChange[xHolder, Y[i] + j] += decayRate; 
            //                        extraDeltaArea = 0;
            //                        totalDeltaArea -= decayRate;
            //                        previousDA = decayRate;
            //                    }
            //                    else
            //                    {
            //                        VolumeChange[xHolder, Y[i] + j] += extraDeltaArea;
            //                        totalDeltaArea -= extraDeltaArea;
            //                        previousDA = extraDeltaArea;
            //                    }
            //                    s++;
            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }

            //            // Turn direction right/left
            //            if (totalDeltaArea > 0)
            //            {
            //                // Go right
            //                if (WaveAngleIn > -90 && WaveAngleIn < 90)  
            //                {
            //                    int k = 1;

            //                    for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                    {

            //                        extraDeltaArea = previousDA - (decayRate/2);

            //                        if (xHolder + k > pbEnd - 1)
            //                        {
            //                            xHolder = 0;
            //                            k = 0;
            //                        }
            //                        else if (AboveWater[xHolder + k, Y[i] + 1] == 0 && VolumeChange[xHolder + k, Y[i] + 1] < averageChange)
            //                        {
            //                            if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                            {
            //                                VolumeChange[xHolder + k, Y[i] + 1] += totalDeltaArea;
            //                                totalDeltaArea = 0;
            //                                extraDeltaArea = 0;
            //                            }
            //                            else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                            {
            //                                VolumeChange[xHolder + k, Y[i] + 1] += decayRate; 
            //                                extraDeltaArea = 0;
            //                                totalDeltaArea -= decayRate;
            //                                previousDA = decayRate;
            //                            }   
            //                            else
            //                            {
            //                                VolumeChange[xHolder + k, Y[i] + 1] += extraDeltaArea;
            //                                totalDeltaArea -= extraDeltaArea;
            //                                previousDA = extraDeltaArea;
            //                            }
            //                        }
            //                        k++;
            //                        //totalDeltaArea -= extraDeltaArea;
            //                        //previousDA = extraDeltaArea;
            //                    }
            //                }
            //                // go left
            //                else  
            //                {
            //                    int k = 1;

            //                    for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                    {

            //                        extraDeltaArea = previousDA - (decayRate/2);


            //                        if (xHolder - k < 0)
            //                        {
            //                            xHolder = 0;
            //                            k = pbEnd - 1;
            //                        }
            //                        else if (AboveWater[xHolder - k, Y[i] + 1] == 0 && VolumeChange[xHolder - k, Y[i] + 1] < averageChange)
            //                        {
            //                            //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                            if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                            {
            //                                VolumeChange[xHolder - k, Y[i] + 1] += totalDeltaArea;
            //                                totalDeltaArea = 0;
            //                                extraDeltaArea = 0;
            //                            }
            //                            else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                            {
            //                                VolumeChange[xHolder - k, Y[i] + 1] += decayRate; 
            //                                extraDeltaArea = 0;
            //                                totalDeltaArea -= decayRate;
            //                                previousDA = decayRate; 
            //                            }   
            //                            else
            //                            {
            //                                VolumeChange[xHolder - k, Y[i] + 1] += extraDeltaArea;
            //                                totalDeltaArea -= extraDeltaArea;
            //                                previousDA = extraDeltaArea;
            //                            }
            //                        }
            //                        k++;

            //                        //totalDeltaArea -= extraDeltaArea;
            //                        //previousDA = extraDeltaArea;
            //                    }
            //                }
            //            }
            //        }


            //        else if (direction[i] == 3)  // Right
            //        {
            //            xHolder = X[i];

            //            for (int j = jj; ((j < numCells[i]) && (j < sidewaysLimit)) && totalDeltaArea > 0; j++)
            //            {
            //                ////extraDeltaArea = previousDA - decayRate; 
            //                extraDeltaArea = previousDA - (decayRate/2);



            //                if (xHolder + s > pbEnd - 1)
            //                {
            //                    xHolder = 0;
            //                    s = 0;
            //                }

            //                ///

            //                else if (AboveWater[xHolder + s, Y[i]] == 0 && VolumeChange[xHolder + s, Y[i]] < averageChange)
            //                {
            //                    //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                    if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                    {
            //                        VolumeChange[xHolder + s, Y[i]] += totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                        extraDeltaArea = 0;
            //                    }
            //                    else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                    {
            //                        VolumeChange[xHolder + s, Y[i]] += decayRate;
            //                        extraDeltaArea = 0;
            //                        totalDeltaArea -= decayRate;
            //                        previousDA = decayRate;
            //                    }
            //                    else
            //                    {
            //                        VolumeChange[xHolder + s, Y[i]] += extraDeltaArea;
            //                        totalDeltaArea -= extraDeltaArea;
            //                        previousDA = extraDeltaArea;
            //                    }
            //                    s++;
            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }

            //            // Turn direction to up
            //            // Share rest with north going cells, along all X-numcells
            //            if (totalDeltaArea > 0)
            //            {
            //                int k = 1;

            //                for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                {
            //                    extraDeltaArea = previousDA - decayRate;


            //                    if (Y[i] + k >= ymax)
            //                    {
            //                        lost += totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                    }  

            //                    ///
            //                    else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] < averageChange)
            //                    {
            //                        //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                        if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                        {
            //                            VolumeChange[X[i], Y[i] + k] += totalDeltaArea;
            //                            totalDeltaArea = 0;
            //                            extraDeltaArea = 0;
            //                        }
            //                         else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                        {
            //                            VolumeChange[X[i], Y[i] + k] += decayRate; 
            //                            extraDeltaArea = 0;
            //                            totalDeltaArea -= decayRate;
            //                            previousDA = decayRate;
            //                        }
            //                        else
            //                        {
            //                            VolumeChange[X[i], Y[i] + k] += extraDeltaArea;
            //                            totalDeltaArea -= extraDeltaArea;
            //                            previousDA = extraDeltaArea;
            //                        }
            //                    }
            //                    k++;

            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }
            //        }

            //        else if (direction[i] == 5)  // Bottom
            //        {
            //            xHolder = X[i];

            //            for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
            //            {

            //                extraDeltaArea = previousDA - decayRate;


            //                if (Y[i] - j >= ymax)
            //                {
            //                    lost += totalDeltaArea;
            //                    totalDeltaArea = 0;
            //                }
            //                else if (AboveWater[xHolder, Y[i] - j] == 0 && VolumeChange[xHolder, Y[i] - j] < averageChange)
            //                {
            //                    //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                    if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                    {
            //                        VolumeChange[xHolder, Y[i] - j] += totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                        extraDeltaArea = 0;
            //                    }
            //                    else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                    {
            //                        VolumeChange[xHolder, Y[i] - j] += decayRate;
            //                        extraDeltaArea = 0;
            //                        totalDeltaArea -= decayRate;
            //                        previousDA = decayRate;
            //                    }
            //                    else
            //                    {
            //                        VolumeChange[xHolder, Y[i] - j] += extraDeltaArea;
            //                        totalDeltaArea -= extraDeltaArea;
            //                        previousDA = extraDeltaArea;
            //                    }
            //                    s++;
            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }

            //            // Turn direction right/left
            //            if (totalDeltaArea > 0)
            //            {
            //                if (WaveAngleIn > -90 && WaveAngleIn < 90)  // Go right
            //                {
            //                    int k = 1;

            //                    for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                    {
            //                        ////extraDeltaArea = previousDA - decayRate; 
            //                        extraDeltaArea = previousDA - (decayRate/2);



            //                        if (xHolder + k > pbEnd - 1)
            //                        {
            //                            xHolder = 0;
            //                            k = 0;
            //                        }
            //                        else if (AboveWater[xHolder + k, Y[i] - 1] == 0 && VolumeChange[xHolder + k, Y[i] - 1] < averageChange)
            //                        {
            //                            //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                            if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                            {
            //                                VolumeChange[xHolder + k, Y[i] - 1] += totalDeltaArea;
            //                                totalDeltaArea = 0;
            //                                extraDeltaArea = 0;
            //                            }
            //                            else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                            {
            //                                VolumeChange[xHolder + k, Y[i] - 1] += decayRate; 
            //                                extraDeltaArea = 0;
            //                                totalDeltaArea -= decayRate;
            //                                previousDA = decayRate;
            //                            }
            //                            else
            //                            {
            //                                VolumeChange[xHolder + k, Y[i] - 1] += extraDeltaArea;
            //                                totalDeltaArea -= extraDeltaArea;
            //                                previousDA = extraDeltaArea;
            //                            }
            //                        }
            //                        k++;

            //                        //totalDeltaArea -= extraDeltaArea;
            //                        //previousDA = extraDeltaArea;
            //                    }
            //                }
            //                else  // go left
            //                {
            //                    int k = 1;

            //                    for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                    {
            //                        ////extraDeltaArea = previousDA - decayRate;
            //                        extraDeltaArea = previousDA - (decayRate/2);


            //                        if (xHolder - k < 0)
            //                        {
            //                            xHolder = 0;
            //                            k = pbEnd - 1;
            //                        }
            //                        else if (AboveWater[xHolder - k, Y[i] - 1] == 0 && VolumeChange[xHolder - k, Y[i] - 1] < averageChange)
            //                        {
            //                            //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                            if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                            {
            //                                VolumeChange[xHolder - k, Y[i] - 1] += totalDeltaArea;
            //                                totalDeltaArea = 0;
            //                                extraDeltaArea = 0;
            //                            }
            //                            else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                         {
            //                          VolumeChange[xHolder - k, Y[i] - 1] += decayRate; 
            //                          extraDeltaArea = 0;
            //                          totalDeltaArea -= decayRate;
            //                          previousDA = decayRate;
            //                         }
            //                            else
            //                            {
            //                                VolumeChange[xHolder - k, Y[i] - 1] += extraDeltaArea;
            //                                totalDeltaArea -= extraDeltaArea;
            //                                previousDA = extraDeltaArea;
            //                            }
            //                        }
            //                        k++;

            //                        //totalDeltaArea -= extraDeltaArea;
            //                        //previousDA = extraDeltaArea;

            //                    }
            //                }
            //            }
            //        }


            //        else if (direction[i] == 7)  // Left
            //        {
            //            xHolder = X[i];

            //            for (int j = jj; ((j < numCells[i]) && (j < sidewaysLimit)) && totalDeltaArea > 0; j++)
            //            {
            //                ////extraDeltaArea = previousDA - decayRate;
            //                extraDeltaArea = previousDA - (decayRate/2);                            


            //                if (xHolder - s < 0)
            //                {
            //                    xHolder = pbEnd - 1;
            //                    s = 0;
            //                }
            //                else if (AboveWater[xHolder - s, Y[i]] == 0 && VolumeChange[xHolder - s, Y[i]] < averageChange)
            //                {
            //                    //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                    if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                    {
            //                        VolumeChange[xHolder - s, Y[i]] += totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                        extraDeltaArea = 0;
            //                    }
            //                    else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                    {
            //                        VolumeChange[xHolder - s, Y[i]] += decayRate;
            //                        extraDeltaArea = 0;
            //                        totalDeltaArea -= decayRate;
            //                        previousDA = decayRate;
            //                    }
            //                    else
            //                    {
            //                        VolumeChange[xHolder - s, Y[i]] += extraDeltaArea;
            //                        totalDeltaArea -= extraDeltaArea;
            //                        previousDA = extraDeltaArea;
            //                    }
            //                    s++;
            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }

            //            if (totalDeltaArea > 0)
            //            {
            //                // Turn direction to up

            //                int k = 1;

            //                for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                {
            //                    //
            //                    extraDeltaArea = previousDA - decayRate;


            //                    if (Y[i] + k >= ymax)
            //                    {
            //                        lost += totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                    }
            //                    else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] < averageChange)
            //                    {
            //                        //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                        if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                        {
            //                            VolumeChange[X[i], Y[i] + k] += totalDeltaArea;
            //                            totalDeltaArea = 0;
            //                            extraDeltaArea = 0;
            //                        }
            //                        else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                        {
            //                            VolumeChange[X[i], Y[i] + k] += decayRate; 
            //                            extraDeltaArea = 0;
            //                            totalDeltaArea -= decayRate;
            //                            previousDA = decayRate;
            //                        }
            //                        else
            //                        {
            //                            VolumeChange[X[i], Y[i] + k] += extraDeltaArea;
            //                            totalDeltaArea -= extraDeltaArea;
            //                            previousDA = extraDeltaArea;
            //                        }
            //                    }
            //                    k++;
            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }
            //        }
            //    }

            //    //
            //    // Delta Area < 0
            //    //
            //    else if (DeltaArea < 0)
            //    {                    
            //        averageChange = averageChange * -1;

            //        firstDeltaArea = Math.Abs(DeltaArea * firstpercent);

            //        if (numCells[i] <= 1)
            //        {
            //            numCells[i] = 2;
            //        }

            //        if (VolumeChange[X[i], Y[i]] > averageChange)
            //        {
            //            VolumeChange[X[i], Y[i]] -= firstDeltaArea;
            //        }
            //        numCells[i]--;

            //        int xHolder;
            //        int s = 0;

            //        double extraDeltaArea = Math.Abs(DeltaArea + firstDeltaArea);           // How much material do we have?
            //        double totalDeltaArea = Math.Abs(DeltaArea + firstDeltaArea);           // Keep tracks of little bits that are left.
            //        double A = Math.Abs(DeltaArea + firstDeltaArea);                        // End Amount
            //        double P = 1;                                                           // Start Amount
            //        double t;

            //        //if (numCells[i] < shortShoreface)
            //        //{
            //        //    t = MaxDist - 1;                                     // time
            //        //}
            //        //else
            //        //{
            //            t = numCells[i] - 1;
            //        //}                                             // time



            //        double decayRate = 0.01; //Math.Abs(firstDeltaArea); // Math.Abs(firstDeltaArea * UPpercent);     // r, decay rate
            //        double previousDA = Math.Abs(firstDeltaArea);

            //        if (direction[i] == 1)  // Up
            //        {
            //            xHolder = X[i];

            //            for (int j = 1; j < numCells[i] && totalDeltaArea > 0; j++)
            //            {
            //                //
            //                extraDeltaArea = previousDA - decayRate;


            //                if (Y[i] + j >= ymax)
            //                {
            //                    lost += totalDeltaArea;
            //                    totalDeltaArea = 0;
            //                }
            //                else if (AboveWater[X[i], Y[i] + j] == 0 && VolumeChange[X[i], Y[i] + j] > averageChange)
            //                {
            //                    //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                    if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)    
            //                    {
            //                        VolumeChange[X[i], Y[i] + j] -= totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                        extraDeltaArea = 0;
            //                    }
            //                    else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                 {
            //                  VolumeChange[X[i], Y[i] + j] -= decayRate; 
            //                  extraDeltaArea = 0;
            //                  totalDeltaArea -= decayRate;
            //                  previousDA = decayRate;
            //                 }
            //                    else
            //                    {
            //                        VolumeChange[X[i], Y[i] + j] -= extraDeltaArea;
            //                        totalDeltaArea -= extraDeltaArea;
            //                        previousDA = extraDeltaArea;
            //                    }
            //                    s++;

            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }

            //            // Turn direction right/left
            //            if (totalDeltaArea > 0)
            //            {
            //                if (WaveAngleIn > -90 && WaveAngleIn < 90)  // Go right
            //                {
            //                    int k = 1;

            //                    for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                    {
            //                        ////extraDeltaArea = previousDA - decayRate; 
            //                        extraDeltaArea = previousDA - (decayRate/2);


            //                        if (xHolder + k > pbEnd - 1)
            //                        {
            //                            xHolder = 0;
            //                            k = 0;
            //                        }
            //                        else if (AboveWater[xHolder + k, Y[i] - 1] == 0 && VolumeChange[xHolder + k, Y[i] - 1] < averageChange)
            //                        {
            //                            //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                            if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                            {
            //                                VolumeChange[xHolder + k, Y[i] - 1] -= totalDeltaArea;
            //                                totalDeltaArea = 0;
            //                                extraDeltaArea = 0;
            //                            }
            //                            else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                         {
            //                          VolumeChange[xHolder + k, Y[i] - 1] -= decayRate; 
            //                          extraDeltaArea = 0;
            //                          totalDeltaArea -= decayRate;
            //                          previousDA = decayRate;
            //                         }
            //                            else
            //                            {
            //                                VolumeChange[xHolder + k, Y[i] - 1] -= extraDeltaArea;
            //                                totalDeltaArea -= extraDeltaArea;
            //                                previousDA = extraDeltaArea;
            //                            }
            //                        }
            //                        k++;

            //                        //totalDeltaArea -= extraDeltaArea;
            //                        //previousDA = extraDeltaArea;
            //                    }
            //                }
            //                else  // go left
            //                {
            //                    int k = 1;

            //                    for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                    {
            //                        ////extraDeltaArea = previousDA - decayRate; 
            //                        extraDeltaArea = previousDA - (decayRate/2);


            //                        if (xHolder - k < 0)
            //                        {
            //                            xHolder = 0;
            //                            k = pbEnd - 1;
            //                        }
            //                        else if (AboveWater[xHolder - k, Y[i] - 1] == 0 && VolumeChange[xHolder - k, Y[i] - 1] < averageChange)
            //                        {
            //                            //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                            if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                            {
            //                                VolumeChange[xHolder - k, Y[i] - 1] -= totalDeltaArea;
            //                                totalDeltaArea = 0;
            //                                extraDeltaArea = 0;
            //                            }
            //                            else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                         {
            //                          VolumeChange[xHolder - k, Y[i] - 1] -= decayRate; 
            //                          extraDeltaArea = 0;
            //                          totalDeltaArea -= decayRate;
            //                          previousDA = decayRate;
            //                         }
            //                            else
            //                            {
            //                                VolumeChange[xHolder - k, Y[i] - 1] -= extraDeltaArea;
            //                                totalDeltaArea -= extraDeltaArea;
            //                                previousDA = extraDeltaArea;
            //                            }
            //                        }
            //                        k++;

            //                        //totalDeltaArea -= extraDeltaArea;
            //                        //previousDA = extraDeltaArea;

            //                    }
            //                }
            //            }
            //        }

            //        else if (direction[i] == 3)  // Right
            //        {
            //            xHolder = X[i];

            //            for (int j = 1; ((j < numCells[i]) && (j < sidewaysLimit)) && totalDeltaArea > 0; j++)
            //            {
            //                ////extraDeltaArea = previousDA - decayRate;
            //                extraDeltaArea = previousDA - (decayRate/2);


            //                if (xHolder + s > pbEnd - 1)
            //                {
            //                    xHolder = 0;
            //                    s = 0;
            //                }
            //                else if (AboveWater[xHolder + s, Y[i]] == 0 && VolumeChange[xHolder + s, Y[i]] > averageChange)
            //                {
            //                    //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                    if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                    {
            //                        VolumeChange[xHolder + s, Y[i]] -= totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                        extraDeltaArea = 0;
            //                    }
            //                    else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                 {
            //                  VolumeChange[xHolder + s, Y[i]] -= decayRate; 
            //                  extraDeltaArea = 0;
            //                  totalDeltaArea -= decayRate;
            //                  previousDA = decayRate;
            //                 }
            //                    else
            //                    {
            //                        VolumeChange[xHolder + s, Y[i]] -= extraDeltaArea;
            //                        totalDeltaArea -= extraDeltaArea;
            //                        previousDA = extraDeltaArea;
            //                    }
            //                    s++;
            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }


            //            if (totalDeltaArea > 0)
            //            {
            //                // Turn direction to up

            //                int k = 1;

            //                for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                {

            //                    extraDeltaArea = previousDA - decayRate;


            //                    if (Y[i] + k >= ymax)
            //                    {
            //                        lost += totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                    }
            //                    else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] > averageChange)
            //                    {
            //                        //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                        if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                        {
            //                            VolumeChange[X[i], Y[i] + k] -= totalDeltaArea;
            //                            totalDeltaArea = 0;
            //                            extraDeltaArea = 0;
            //                        }
            //                        else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                     {
            //                      VolumeChange[X[i], Y[i] + k] -= decayRate; 
            //                      extraDeltaArea = 0;
            //                      totalDeltaArea -= decayRate;
            //                      previousDA = decayRate;
            //                     }
            //                        else
            //                        {
            //                            VolumeChange[X[i], Y[i] + k] -= extraDeltaArea;
            //                            totalDeltaArea -= extraDeltaArea;
            //                            previousDA = extraDeltaArea;
            //                        }
            //                    }
            //                    k++;
            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }
            //        }
            //        else if (direction[i] == 5)  // Bottom
            //        {
            //            xHolder = X[i];

            //            for (int j = 1; j < numCells[i] && totalDeltaArea > 0; j++)
            //            {

            //                extraDeltaArea = previousDA - decayRate;



            //                if (Y[i] - j >= ymax)
            //                {
            //                    lost += totalDeltaArea;
            //                    totalDeltaArea = 0;
            //                }
            //                else if (AboveWater[X[i], Y[i] - j] == 0 && VolumeChange[X[i], Y[i] - j] > averageChange)
            //                {
            //                    //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                    if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                    {
            //                        VolumeChange[X[i], Y[i] - j] -= totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                        extraDeltaArea = 0;
            //                    }
            //                    else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                 {
            //                  VolumeChange[X[i], Y[i] - j] -= decayRate; 
            //                  extraDeltaArea = 0;
            //                  totalDeltaArea -= decayRate;
            //                  previousDA = decayRate;
            //                 }
            //                    else
            //                    {
            //                        VolumeChange[X[i], Y[i] - j] -= extraDeltaArea;
            //                        totalDeltaArea -= extraDeltaArea;
            //                        previousDA = extraDeltaArea;
            //                    }
            //                    s++;
            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }

            //            // Turn direction right/left
            //            if (totalDeltaArea > 0)
            //            {
            //                if (WaveAngleIn > -90 && WaveAngleIn < 90)  // Go right
            //                {
            //                    int k = 1;

            //                    for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                    {
            //                        ////extraDeltaArea = previousDA - decayRate;
            //                        extraDeltaArea = previousDA - (decayRate/2);


            //                        if (xHolder + k > pbEnd - 1)
            //                        {
            //                            xHolder = 0;
            //                            k = 0;
            //                        }
            //                        else if (AboveWater[xHolder + k, Y[i] - 1] == 0 && VolumeChange[xHolder + k, Y[i] - 1] < averageChange)
            //                        {
            //                            //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                            if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                            {
            //                                VolumeChange[xHolder + k, Y[i] - 1] -= totalDeltaArea;
            //                                totalDeltaArea = 0;
            //                                extraDeltaArea = 0;
            //                            }
            //                            else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                         {
            //                          VolumeChange[xHolder + k, Y[i] - 1] -= decayRate; 
            //                          extraDeltaArea = 0;
            //                          totalDeltaArea -= decayRate;
            //                          previousDA = decayRate;
            //                         }
            //                            else
            //                            {
            //                                VolumeChange[xHolder + k, Y[i] - 1] -= extraDeltaArea; 
            //                                totalDeltaArea -= extraDeltaArea;
            //                                previousDA = extraDeltaArea;
            //                            }
            //                        }
            //                        k++;

            //                        //totalDeltaArea -= extraDeltaArea;
            //                        //previousDA = extraDeltaArea;
            //                    }
            //                }
            //                else  // go left
            //                {
            //                    int k = 1;

            //                    for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                    {
            //                        ////extraDeltaArea = previousDA - decayRate;
            //                        extraDeltaArea = previousDA - (decayRate/2);


            //                        if (xHolder - k < 0)
            //                        {
            //                            xHolder = 0;
            //                            k = pbEnd - 1;
            //                        }
            //                        else if (AboveWater[xHolder - k, Y[i] - 1] == 0 && VolumeChange[xHolder - k, Y[i] - 1] < averageChange)
            //                        {
            //                            //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                            if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                            {
            //                                VolumeChange[xHolder - k, Y[i] - 1] -= totalDeltaArea;
            //                                totalDeltaArea = 0;
            //                                extraDeltaArea = 0;
            //                            }
            //                            else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                         {
            //                          VolumeChange[xHolder - k, Y[i] - 1] -= decayRate; 
            //                          extraDeltaArea = 0;
            //                          totalDeltaArea -= decayRate;
            //                          previousDA = decayRate;
            //                         }
            //                            else
            //                            {
            //                                VolumeChange[xHolder - k, Y[i] - 1] -= extraDeltaArea;
            //                                totalDeltaArea -= extraDeltaArea;
            //                                previousDA = extraDeltaArea;
            //                            }
            //                        }
            //                        k++;

            //                        //totalDeltaArea -= extraDeltaArea;
            //                        //previousDA = extraDeltaArea;
            //                    }
            //                }
            //            }
            //        }


            //        else if (direction[i] == 7)  // Left
            //        {
            //            xHolder = X[i];

            //            for (int j = 1; ((j < numCells[i]) && (j < sidewaysLimit)) && totalDeltaArea > 0; j++)
            //            {
            //                ////extraDeltaArea = previousDA - decayRate;
            //                extraDeltaArea = previousDA - (decayRate/2);


            //                if (xHolder - s < 0)
            //                {
            //                    xHolder = pbEnd - 1;
            //                    s = 0;
            //                }
            //                else if (AboveWater[xHolder - s, Y[i]] == 0 && VolumeChange[xHolder - s, Y[i]] > averageChange)
            //                {
            //                    //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                    if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                    {
            //                        VolumeChange[xHolder - s, Y[i]] -= totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                        extraDeltaArea = 0;
            //                    }
            //                    else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                 {
            //                  VolumeChange[xHolder - s, Y[i]] -= decayRate; 
            //                  extraDeltaArea = 0;
            //                  totalDeltaArea -= decayRate;
            //                  previousDA = decayRate;
            //                 }
            //                    else
            //                    {
            //                        VolumeChange[xHolder - s, Y[i]] -= extraDeltaArea;
            //                        totalDeltaArea -= extraDeltaArea;
            //                        previousDA = extraDeltaArea;
            //                    }
            //                    s++;
            //                }

            //                //totalDeltaArea -= extraDeltaArea;
            //                //previousDA = extraDeltaArea;
            //            }


            //            if (totalDeltaArea > 0)
            //            {
            //                // Turn direction to up

            //                int k = 1;

            //                for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //                {
            //                    //
            //                    extraDeltaArea = previousDA - decayRate;


            //                    if (Y[i] + k >= ymax)
            //                    {
            //                        lost += totalDeltaArea;
            //                        totalDeltaArea = 0;
            //                    }
            //                    else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] > averageChange)
            //                    {
            //                        //if (totalDeltaArea < extraDeltaArea || extraDeltaArea < 0)
            //                        if (totalDeltaArea < extraDeltaArea || totalDeltaArea < decayRate)
            //                        {
            //                            VolumeChange[X[i], Y[i] + k] -= totalDeltaArea;
            //                            totalDeltaArea = 0;
            //                            extraDeltaArea = 0;
            //                        }
            //                        else if ((extraDeltaArea <= 0 && totalDeltaArea > 0) || (extraDeltaArea < decayRate))
            //                     {
            //                      VolumeChange[X[i], Y[i] + k] -= decayRate; 
            //                      extraDeltaArea = 0;
            //                      totalDeltaArea -= decayRate;
            //                      previousDA = decayRate;
            //                     }
            //                        else
            //                        {
            //                            VolumeChange[X[i], Y[i] + k] -= extraDeltaArea;
            //                            totalDeltaArea -= extraDeltaArea;
            //                            previousDA = extraDeltaArea;
            //                        }
            //                    }
            //                    k++;
            //                    //totalDeltaArea -= extraDeltaArea;
            //                    //previousDA = extraDeltaArea;
            //                }
            //            }
            //        }

            //        //if (direction[i] == 1)  // Up
            //        //{
            //        //    xHolder = X[i];

            //        //    for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
            //        //    {
            //        //        extraDeltaArea = previousDA - decayRate;

            //        //        if (Y[i] + j >= ymax)
            //        //        {
            //        //            lost += totalDeltaArea;
            //        //            totalDeltaArea = 0;
            //        //        }
            //        //        else if (AboveWater[xHolder, Y[i] + j] == 0 && VolumeChange[xHolder, Y[i] + j] < averageChange)
            //        //        {
            //        //            if (totalDeltaArea < extraDeltaArea)
            //        //            {
            //        //                VolumeChange[xHolder, Y[i] + j] -= totalDeltaArea;
            //        //                totalDeltaArea = 0;
            //        //                extraDeltaArea = 0;
            //        //            }
            //        //            else
            //        //            {
            //        //                VolumeChange[xHolder, Y[i] + j] -= extraDeltaArea;
            //        //            }
            //        //            s++;
            //        //        }
            //        //        totalDeltaArea -= extraDeltaArea;
            //        //        previousDA = extraDeltaArea;
            //        //    }

            //        //    // Turn direction right/left
            //        //    if (totalDeltaArea > 0)
            //        //    {
            //        //        if (WaveAngleIn > -90 && WaveAngleIn < 90)  // Go right
            //        //        {
            //        //            int k = 1;

            //        //            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //        //            {
            //        //                extraDeltaArea = previousDA - decayRate;

            //        //                if (xHolder + k > pbEnd - 1)
            //        //                {
            //        //                    xHolder = 0;
            //        //                    k = 0;
            //        //                }
            //        //                else if (AboveWater[xHolder + k, Y[i] + 1] == 0 && VolumeChange[xHolder + k, Y[i] + 1] < averageChange)
            //        //                {
            //        //                    if (totalDeltaArea < extraDeltaArea)
            //        //                    {
            //        //                        VolumeChange[xHolder + k, Y[i] + 1] -= totalDeltaArea;
            //        //                        totalDeltaArea = 0;
            //        //                        extraDeltaArea = 0;
            //        //                    }
            //        //                    else
            //        //                    {
            //        //                        VolumeChange[xHolder + k, Y[i] + 1] -= extraDeltaArea;
            //        //                    }
            //        //                }
            //        //                k++;

            //        //                totalDeltaArea -= extraDeltaArea;
            //        //                previousDA = extraDeltaArea;
            //        //            }
            //        //        }
            //        //        else  // go left
            //        //        {
            //        //            int k = 1;

            //        //            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //        //            {
            //        //                extraDeltaArea = previousDA - decayRate;

            //        //                if (xHolder - k < 0)
            //        //                {
            //        //                    xHolder = 0;
            //        //                    k = pbEnd - 1;
            //        //                }
            //        //                else if (AboveWater[xHolder - k, Y[i] + 1] == 0 && VolumeChange[xHolder - k, Y[i] + 1] < averageChange)
            //        //                {
            //        //                    if (totalDeltaArea < extraDeltaArea)
            //        //                    {
            //        //                        VolumeChange[xHolder - k, Y[i] + 1] -= totalDeltaArea;
            //        //                        totalDeltaArea = 0;
            //        //                        extraDeltaArea = 0;
            //        //                    }
            //        //                    else
            //        //                    {
            //        //                        VolumeChange[xHolder - k, Y[i] + 1] -= extraDeltaArea;
            //        //                    }
            //        //                }
            //        //                k++;

            //        //                totalDeltaArea -= extraDeltaArea;
            //        //                previousDA = extraDeltaArea;
            //        //            }
            //        //        }
            //        //    }
            //        //}


            //        //else if (direction[i] == 3)  // Right
            //        //{
            //        //    xHolder = X[i];

            //        //    for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
            //        //    {
            //        //        extraDeltaArea = previousDA - decayRate;

            //        //        if (xHolder + s > pbEnd - 1)
            //        //        {
            //        //            xHolder = 0;
            //        //            s = 0;
            //        //        }
            //        //        else if (AboveWater[xHolder + s, Y[i]] == 0 && VolumeChange[xHolder + s, Y[i]] < averageChange)
            //        //        {
            //        //            if (totalDeltaArea < extraDeltaArea)
            //        //            {
            //        //                VolumeChange[xHolder + s, Y[i]] -= totalDeltaArea;
            //        //                totalDeltaArea = 0;
            //        //                extraDeltaArea = 0;
            //        //            }
            //        //            else
            //        //            {
            //        //                VolumeChange[xHolder + s, Y[i]] -= extraDeltaArea;
            //        //            }
            //        //            s++;
            //        //        }
            //        //        totalDeltaArea -= extraDeltaArea;
            //        //        previousDA = extraDeltaArea;
            //        //    }

            //        //    // Turn direction to up
            //        //    // Share rest with north going cells, along all X-numcells
            //        //    if (totalDeltaArea > 0)
            //        //    {
            //        //        int k = 1;

            //        //        for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //        //        {
            //        //            extraDeltaArea = previousDA - decayRate;

            //        //            if (Y[i] + k >= ymax)
            //        //            {
            //        //                lost += totalDeltaArea;
            //        //                totalDeltaArea = 0;
            //        //            }
            //        //            else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] < averageChange)
            //        //            {
            //        //                if (totalDeltaArea < extraDeltaArea)
            //        //                {
            //        //                    VolumeChange[X[i], Y[i] + k] -= totalDeltaArea;
            //        //                    totalDeltaArea = 0;
            //        //                    extraDeltaArea = 0;
            //        //                }
            //        //                else
            //        //                {
            //        //                    VolumeChange[X[i], Y[i] + k] -= extraDeltaArea;
            //        //                }
            //        //            }
            //        //            k++;

            //        //            totalDeltaArea -= extraDeltaArea;
            //        //            previousDA = extraDeltaArea;
            //        //        }
            //        //    }
            //        //}
            //        ////else if (direction[i] == 5)  // Bottom
            //        ////{
            //        ////    for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
            //        ////    {
            //        ////        extraDeltaArea = previousDA - decayRate;

            //        ////        if (Y[i] - j >= ymax)
            //        ////        {
            //        ////            lost += totalDeltaArea;
            //        ////            totalDeltaArea = 0;
            //        ////        }
            //        ////        else if (AboveWater[X[i], Y[i] - j] == 0 && VolumeChange[X[i], Y[i] - j] < averageChange)
            //        ////        {
            //        ////            if (totalDeltaArea < extraDeltaArea)
            //        ////            {
            //        ////                VolumeChange[X[i], Y[i] - j] += totalDeltaArea;
            //        ////                totalDeltaArea = 0;
            //        ////                extraDeltaArea = 0;
            //        ////            }
            //        ////            else
            //        ////            {
            //        ////                VolumeChange[X[i], Y[i] - j] += extraDeltaArea;
            //        ////            }
            //        ////        }
            //        ////        totalDeltaArea -= extraDeltaArea;
            //        ////        previousDA = extraDeltaArea;
            //        ////    }
            //        ////}

            //        //else if (direction[i] == 5)  // Bottom
            //        //{
            //        //    xHolder = X[i];

            //        //    for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
            //        //    {
            //        //        extraDeltaArea = previousDA - decayRate;

            //        //        if (Y[i] - j >= ymax)
            //        //        {
            //        //            lost += totalDeltaArea;
            //        //            totalDeltaArea = 0;
            //        //        }
            //        //        else if (AboveWater[xHolder, Y[i] - j] == 0 && VolumeChange[xHolder, Y[i] - j] < averageChange)
            //        //        {
            //        //            if (totalDeltaArea < extraDeltaArea)
            //        //            {
            //        //                VolumeChange[xHolder, Y[i] - j] -= totalDeltaArea;
            //        //                totalDeltaArea = 0;
            //        //                extraDeltaArea = 0;
            //        //            }
            //        //            else
            //        //            {
            //        //                VolumeChange[xHolder, Y[i] - j] -= extraDeltaArea;
            //        //            }
            //        //            s++;
            //        //        }
            //        //        totalDeltaArea -= extraDeltaArea;
            //        //        previousDA = extraDeltaArea;
            //        //    }

            //        //    // Turn direction right/left
            //        //    if (totalDeltaArea > 0)
            //        //    {
            //        //        if (WaveAngleIn > -90 && WaveAngleIn < 90)  // Go right
            //        //        {
            //        //            int k = 1;

            //        //            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //        //            {
            //        //                extraDeltaArea = previousDA - decayRate;

            //        //                if (xHolder + k > pbEnd - 1)
            //        //                {
            //        //                    xHolder = 0;
            //        //                    k = 0;
            //        //                }
            //        //                else if (AboveWater[xHolder + k, Y[i] - 1] == 0 && VolumeChange[xHolder + k, Y[i] - 1] < averageChange)
            //        //                {
            //        //                    if (totalDeltaArea < extraDeltaArea)
            //        //                    {
            //        //                        VolumeChange[xHolder + k, Y[i] - 1] -= totalDeltaArea;
            //        //                        totalDeltaArea = 0;
            //        //                        extraDeltaArea = 0;
            //        //                    }
            //        //                    else
            //        //                    {
            //        //                        VolumeChange[xHolder + k, Y[i] - 1] -= extraDeltaArea;
            //        //                    }
            //        //                }
            //        //                k++;

            //        //                totalDeltaArea -= extraDeltaArea;
            //        //                previousDA = extraDeltaArea;
            //        //            }
            //        //        }
            //        //        else  // go left
            //        //        {
            //        //            int k = 1;

            //        //            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //        //            {
            //        //                extraDeltaArea = previousDA - decayRate;

            //        //                if (xHolder - k < 0)
            //        //                {
            //        //                    xHolder = 0;
            //        //                    k = pbEnd - 1;
            //        //                }
            //        //                else if (AboveWater[xHolder - k, Y[i] - 1] == 0 && VolumeChange[xHolder - k, Y[i] - 1] < averageChange)
            //        //                {
            //        //                    if (totalDeltaArea < extraDeltaArea)
            //        //                    {
            //        //                        VolumeChange[xHolder - k, Y[i] - 1] -= totalDeltaArea;
            //        //                        totalDeltaArea = 0;
            //        //                        extraDeltaArea = 0;
            //        //                    }
            //        //                    else
            //        //                    {
            //        //                        VolumeChange[xHolder - k, Y[i] - 1] -= extraDeltaArea;
            //        //                    }
            //        //                }
            //        //                k++;

            //        //                totalDeltaArea -= extraDeltaArea;
            //        //                previousDA = extraDeltaArea;
            //        //            }
            //        //        }
            //        //    }
            //        //}


            //        //else if (direction[i] == 7)  // Left
            //        //{
            //        //    xHolder = X[i];

            //        //    for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
            //        //    {
            //        //        extraDeltaArea = previousDA - decayRate;

            //        //        if (xHolder - s < 0)
            //        //        {
            //        //            xHolder = pbEnd - 1;
            //        //            s = 0;
            //        //        }
            //        //        else if (AboveWater[xHolder - s, Y[i]] == 0 && VolumeChange[xHolder - s, Y[i]] < averageChange)
            //        //        {
            //        //            if (totalDeltaArea < extraDeltaArea)
            //        //            {
            //        //                VolumeChange[xHolder - s, Y[i]] -= totalDeltaArea;
            //        //                totalDeltaArea = 0;
            //        //                extraDeltaArea = 0;
            //        //            }
            //        //            else
            //        //            {
            //        //                VolumeChange[xHolder - s, Y[i]] -= extraDeltaArea;
            //        //            }
            //        //            s++;
            //        //        }

            //        //        totalDeltaArea -= extraDeltaArea;
            //        //        previousDA = extraDeltaArea;
            //        //    }


            //        //    if (totalDeltaArea > 0)
            //        //    {
            //        //        // Turn direction to up

            //        //        int k = 1;

            //        //        for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
            //        //        {
            //        //            extraDeltaArea = previousDA - decayRate;

            //        //            if (Y[i] + k >= ymax)
            //        //            {
            //        //                lost += totalDeltaArea;
            //        //                totalDeltaArea = 0;
            //        //            }
            //        //            else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] < averageChange)
            //        //            {
            //        //                if (totalDeltaArea < extraDeltaArea)
            //        //                {
            //        //                    VolumeChange[X[i], Y[i] + k] -= totalDeltaArea;
            //        //                    totalDeltaArea = 0;
            //        //                    extraDeltaArea = 0;
            //        //                }
            //        //                else
            //        //                {
            //        //                    VolumeChange[X[i], Y[i] + k] -= extraDeltaArea;
            //        //                }
            //        //            }
            //        //            k++;
            //        //            totalDeltaArea -= extraDeltaArea;
            //        //            previousDA = extraDeltaArea;
            //        //        }
            //        //    }
            //        //}
            //    }
            //}

            //// DEBUGGING START
            //if (counter == 365 && ((i == 88) || (i == 89) || (i == 90) || (i == 91) || (i == 92) || (i == 93) || (i == 94) || (i == 95) || (i == 96) || (i == 97) || (i == 98) || (i == 99) || (i == 100)))
            //{
            //    StreamWriter DEBUG_FILE_VolChange = File.AppendText("OUTPUT_FILES/DEBUG_FILE_VolChange_" + i + ".out");
            //    for (int s = ymax - 1; s >= 0; s--)
            //    {
            //        for (int r = 0; r < pbEnd; r++)
            //        {
            //            DEBUG_FILE_VolChange.Write(VolumeChange[r, s] + " ");
            //        }
            //        DEBUG_FILE_VolChange.Write(Environment.NewLine);
            //    }                  
            //    DEBUG_FILE_VolChange.Close();
            //}
            //// DEBUGGING END
        }




        void ErodeTheBeach(int i)
        {
            // This function decreases the amount of sand in each cell of the TotalBeachCell array 
            // by a uniform amount (ErosionRatePerYear)                     
            // Changes PercentFullSand[][]                              
            // LMV                                          

            //double PercentEroded = 0.0;

            //if (InShadow[i] == 'n')
            //{
            //    //PercentEroded = ((ErosionRatePerYear * TimeStepValue) / 365) / CellWidth;
            //    PercentEroded = ((ErosionRatePerYear * CellWidth * TElevationCS[X[i], Y[i]] * TimeStepValue) / 365);
            //}
            //else if (InShadow[i] == 'y')
            //{
            //    PercentEroded = 0.0;
            //}

            //// Not enough sand...
            ////if (PercentEroded > PercentFullSand[X[i], Y[i]])
            //if (PercentEroded > Volume[X[i], Y[i]])
            //{
            //    // ...and no rock
            //    if (PercentFullRock[X[i], Y[i]] == 0.0)
            //    {
            //        // ...but there is sand behind that can be stolen
            //        //if (PercentEroded < (PercentFullSand[X[i], Y[i]] + PercentFullSand[XBehind[i], YBehind[i]]))
            //        if (PercentEroded < (Volume[X[i], Y[i]] + Volume[XBehind[i], YBehind[i]]))
            //        {
            //            //PercentFullSand[XBehind[i], YBehind[i]] -= PercentEroded - PercentFullSand[X[i], Y[i]];
            //            //PercentFullSand[X[i], Y[i]] = 0.0;
            //            Volume[XBehind[i], YBehind[i]] -= PercentEroded - Volume[X[i], Y[i]];
            //            Volume[X[i], Y[i]] = 0.0;
            //        }

            //        //else if (PercentEroded > (PercentFullSand[X[i], Y[i]] + PercentFullSand[XBehind[i], YBehind[i]]))
            //        else if (PercentEroded > (Volume[X[i], Y[i]] + Volume[XBehind[i], YBehind[i]]))
            //        {
            //            Volume[XBehind[i], YBehind[i]] = 0.0;
            //            Volume[X[i], Y[i]] = 0.0;
            //        }
            //    }

            //    else
            //    {

            //        Volume[X[i], Y[i]] = 0.0;
            //    }
            //}

            ////normal case, enough sand
            //else
            //{
            //    Volume[X[i], Y[i]] -= PercentEroded;
            //}
        }

        void FixBeach()
        {
            ////// Hopefully addresses strange problems caused by filling/emptying of cells
            ////// Looks at entire data set                         
            ////// Find unattached pieces of sand and moves them back to the shore      
            ////// Takes care of 'floating bits' of sand                    
            ////// Also takes care of over/under filled beach pieces                
            ////// Revised 5/21/02 to move sand to all adjacent neighbors sandrevt.c        
            ////// Changes global variable PercentFullSand[][]                  
            ////// Uses and can change AllBeach[][]                     
            ////// sandrevx.c - added sweepsign to reduce chances of asymmetrical artifacts 
            ////// LMV rock fix - do not fix bare bedrock cells       

            //int i, x, y, sweepsign, done, counter;
            //int fillcells3 = 0;
            //int Corner = 0;
            //int ystart;

            //if (RandZeroToOne() * 2 > 1)
            //{
            //    sweepsign = 1;
            //}
            //else
            //{
            //    sweepsign = 0;
            //}

            //for (y = 1; y < ShadowYMax - 1; y++)
            //{
            //    for (i = 1; i < pbEnd - 1; i++)
            //    {
            //        if (sweepsign == 1)
            //        {
            //            x = i;
            //        }
            //        else
            //        {
            //            x = (pbEnd - 1) - i;
            //        }

            //        Corner = 0;

            //            // Take care of 'loose' bits of sand

            //            if (Corner == 0)
            //            {
            //                fillcells3 = 0;

            //                // Beach in cell, but bottom, top, right, and left neighbors have some in
            //                if ((Elevation[x, y] != 0.0) &&
            //                    (Elevation[x, y + 1] > 0) &&
            //                    (Elevation[x + 1, y] > 0) &&
            //                    (Elevation[x, y - 1] > 0) &&
            //                    (Elevation[x - 1, y] > 0) &&
            //                    (AboveWater[x, y] == 0))
            //                {

            //                    // distribute to partially full neighbors
            //                    if ((PercentFullSand[x, y - 1] < MaxFillCell) &&
            //                    ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > 0.0))
            //                    //if (((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) < WaterHeight) &&
            //                    //((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > 0.0))
            //                    {
            //                        fillcells3 += 1;
            //                    }

            //                    if (((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) < MaxFillCell) &&
            //                        ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0))
            //                    //if (((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) < WaterHeight) &&
            //                    //    ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0))
            //                    {
            //                        fillcells3 += 1;
            //                    }
            //                    if (((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) < MaxFillCell) &&
            //                        ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0))
            //                    //if (((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) < WaterHeight) &&
            //                    //    ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0))
            //                    {
            //                        fillcells3 += 1;
            //                    }
            //                    if (((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) < MaxFillCell) &&
            //                        ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0))
            //                    //if (((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) < WaterHeight) &&
            //                    //    ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0))                            
            //                    {
            //                        fillcells3 += 1;
            //                    }

            //                    if ((fillcells3 > 0) && (fillcells3 <= 4))
            //                    {
            //                        if (((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) < MaxFillCell) &&
            //                            ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > 0.0))
            //                        //if (((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) < WaterHeight) &&
            //                        //    ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > 0.0))
            //                        {
            //                            PercentFullSand[x, y - 1] += PercentFullSand[x, y] / fillcells3;
            //                        }
            //                        if (((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) < MaxFillCell) &&
            //                            ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0))
            //                        //if (((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) < WaterHeight) &&
            //                        //    ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > 0.0))
            //                        {
            //                            PercentFullSand[x, y + 1] += PercentFullSand[x, y] / fillcells3;
            //                        }
            //                        if (((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) < MaxFillCell) &&
            //                            ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0))
            //                        //if (((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) < WaterHeight) &&
            //                        //    ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > 0.0))      
            //                        {
            //                            PercentFullSand[x + 1, y] += PercentFullSand[x, y] / fillcells3;
            //                        }
            //                        if (((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) < MaxFillCell) &&
            //                            ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0))
            //                        //if (((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) < WaterHeight) &&
            //                        //    ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > 0.0))
            //                        {
            //                            PercentFullSand[x - 1, y] += PercentFullSand[x, y] / fillcells3;
            //                        }
            //                    }

            //                    else
            //                    {
            //                        ystart = ymax - 1;

            //                        while (AllBeach[x, ystart] == 0)
            //                        {
            //                            ystart -= 1;
            //                        }
            //                        ystart += 1;

            //                        PercentFullSand[x, ystart] += PercentFullSand[x, y];
            //                        PercentFullSand[x, y] = 0.0;
            //                        AllBeach[x, y] = 0;

            //                        ystart = ymax - 1;

            //                        while (AllRock[x, ystart] == 'n')
            //                        {
            //                            ystart -= 1;
            //                        }
            //                        ystart += 1;

            //                        PercentFullRock[x, ystart] += PercentFullRock[x, y];
            //                        PercentFullRock[x, y] = 0.0;
            //                        AllRock[x, y] = 'n';

            //                        if (PercentFullRock[x, ystart] >= MaxFillCell)
            //                        //if (PercentFullRock[x, ystart] > WaterHeight)
            //                        {
            //                            AllRock[x, ystart] = 'y';
            //                            PercentFullRock[x, ystart + 1] += (PercentFullRock[x, ystart] - 1);
            //                            PercentFullRock[x, ystart] = MaxFillCell;
            //                        }
            //                    }

            //                    PercentFullSand[x, y] = 0.0;
            //                    AllBeach[x, y] = 0;

            //                    // If we have overfilled any of the cells in this loop, need to OopsImFull()
            //                    if ((PercentFullSand[x, y - 1] + PercentFullRock[x, y - 1]) > MaxFillCell)
            //                    {
            //                        OopsImFull(x, y - 1);
            //                    }
            //                    if ((PercentFullSand[x - 1, y] + PercentFullRock[x - 1, y]) > MaxFillCell)
            //                    {
            //                        OopsImFull(x - 1, y);
            //                    }
            //                    if ((PercentFullSand[x + 1, y] + PercentFullRock[x + 1, y]) > MaxFillCell)
            //                    {
            //                        OopsImFull(x + 1, y);
            //                    }
            //                    if ((PercentFullSand[x, y + 1] + PercentFullRock[x, y + 1]) > MaxFillCell)
            //                    {
            //                        OopsImFull(x, y + 1);
            //                    }
            //                }
            //            }
            //        }
            //    }

            //    // now make sure there aren't any overfull or underfull cells

            //    done = FALSE;

            //    for (counter = 0; counter < 10 && done == 0; counter++)
            //    {
            //        done = TRUE;

            //        for (y = 1; y < ymax - 1; y++)
            //        {
            //            for (x = 1; x < pbEnd - 1; x++)
            //            {
            //                if ((PercentFullSand[x, y] + PercentFullRock[x, y] > MaxFillCell)
            //                || (PercentFullSand[x, y] + PercentFullRock[x, y] < 0.0)
            //                || PercentFullSand[x, y] < 0.0)
            //                {
            //                    done = FALSE;
            //                }
            //                if (PercentFullSand[x, y] + PercentFullRock[x, y] > MaxFillCell)
            //                {
            //                    OopsImFull(x, y);
            //                }
            //                if (PercentFullSand[x, y] + PercentFullRock[x, y] < -0.000001)
            //                {
            //                    OopsImEmpty(x, y);
            //                }
            //                if (PercentFullSand[x, y] < -0.000001)
            //                {
            //                    OopsImEmpty(x, y);
            //                }
            //            }
            //        }
            //    }
            //}
        }


        //CM - New Slope
        void FindAverageShoreface()
        {
            // Use the ShorelineAngle[] to find which angle the shoreline is facing
            // Calculate the local shoreface slope
            // Calculate which cells will gain/loose material (where the shoreface slope is drawn)

            int i;

            int MinDist = 1;
            //int MaxDist = 20;

            int[] xSFCell = new int[MaxBeachLength];               // x position of the end of the shoreface slope
            int[] ySFCell = new int[MaxBeachLength];               // y position of the end of the shoreface slope

            int[] count = new int[MaxBeachLength];
            int j;
            int k;
            double TotalX;
            double TotalY;
            double XY;
            double Xsq;
            double Ysq;

            Array.Clear(direction, 0, direction.Length);
            Array.Clear(numCells, 0, numCells.Length);

            // Direction we are looking in
            for (i = 0; i <= TotalBeachCells - 1; i++)
            {
                //if ((ShorelineAngle[i] < 0.3926991) && (ShorelineAngle[i] >= -0.3926991))
                //{
                //    direction[i] = 1;         // Top
                //}
                //else if ((ShorelineAngle[i] < -0.3926991) && (ShorelineAngle[i] >= -1.178097))
                //{
                //    direction[i] = 2;           // Top Right
                //}
                //else if ((ShorelineAngle[i] < -1.178097) && (ShorelineAngle[i] >= -1.9634954))
                //{
                //    direction[i] = 3;         // Right
                //}
                //else if ((ShorelineAngle[i] < -1.9634954) && (ShorelineAngle[i] >= -2.7488936))
                //{
                //    direction[i] = 4;           // Bottom Right
                //}
                //else if (((ShorelineAngle[i] < -2.7488936) && (ShorelineAngle[i] >= -3.15905)) || ((ShorelineAngle[i] <= 3.15905) && (ShorelineAngle[i] >= 2.7488936)))
                //{
                //    direction[i] = 5;         // Bottom
                //}
                //else if ((ShorelineAngle[i] < 2.7488936) && (ShorelineAngle[i] >= 1.9634954))
                //{
                //    direction[i] = 6;           // Bottom Left
                //}
                //else if ((ShorelineAngle[i] < 1.9634954) && (ShorelineAngle[i] >= 1.178097))
                //{
                //    direction[i] = 7;         // Left
                //}
                //else if ((ShorelineAngle[i] < 1.178097) && (ShorelineAngle[i] >= 0.3926991))
                //{
                //    direction[i] = 8;           // Top Left
                //}

                //if (ShorelineAngle[i] < 0)
                //{
                //    Angle_1[i] = Angle_1[i] * -1;
                //}



                if ((ShorelineAngle[i] /*+ Angle_1[i]*/ <= 0.785398) && (ShorelineAngle[i]  /*+ Angle_1[i]*/ > -0.785398)) // 0.785...radians = 45o
                {
                    direction[i] = 1;       // Up
                }
                else if ((ShorelineAngle[i]  /*+ Angle_1[i]*/ <= -0.785398) && (ShorelineAngle[i]  /*+ Angle_1[i]*/ > -2.35619449060255))
                {
                    direction[i] = 3;       // Right
                }
                else if (((ShorelineAngle[i]  /*+ Angle_1[i]*/ <= 3.141592654) && (ShorelineAngle[i]  /*+ Angle_1[i]*/ > 2.35619449060255)) || ((ShorelineAngle[i]  /*+ Angle_1[i]*/ <= -2.35619449060255) && (ShorelineAngle[i]  /*+ Angle_1[i]*/ >= -3.141592654))) // 3.141...radians = 180o
                {
                    // CM 07.12.17 - if it's the cell on the end of the spit, it's direction should go right (longshore drift)
                    if (X[i] > X[i + 1] && X[i] > X[i - 1])
                    {
                        direction[i] = 3;
                    }
                    else
                    {
                        direction[i] = 5;       // Down
                    }
                }
                else if ((ShorelineAngle[i]  /*+ Angle_1[i]*/ <= 2.35619449060255) && ShorelineAngle[i]  /*+ Angle_1[i]*/ > 0.785398) // 2.35... radians = 135o
                {
                    direction[i] = 7;       // Left
                }
                else
                {
                    direction[i] = 1;       // Up
                }



                //else if (ShorelineAngle[i] + Angle_1[i] == 0.785398163397448)
                //{
                //    Random rand = new Random();
                //    int RandNo = rand.Next(0, 2);

                //    if (RandNo == 0)
                //    {
                //        RandNo = 5;
                //    }
                //    else if (RandNo == 1)
                //    {
                //        RandNo = 7;
                //    }

                //    direction[i] = RandNo;
                //}
                //else if (ShorelineAngle[i] + Angle_1[i] == -0.785398163397448)
                //{
                //    Random rand = new Random();
                //    int RandNo = rand.Next(0, 2);

                //    if (RandNo == 0)
                //    {
                //        RandNo = 1;
                //    }
                //    else if (RandNo == 1)
                //    {
                //        RandNo = 7;
                //    }

                //    direction[i] = RandNo;
                //}
                //else if (ShorelineAngle[i] + Angle_1[i] == 2.35619449060255)
                //{
                //    Random rand = new Random();
                //    int RandNo = rand.Next(0, 2);

                //    if (RandNo == 0)
                //    {
                //        RandNo = 3;
                //    }
                //    else if (RandNo == 1)
                //    {
                //        RandNo = 5;
                //    }

                //    direction[i] = RandNo;
                //}
                //else if (ShorelineAngle[i] + Angle_1[i] == -2.35619449060255)
                //{
                //    Random rand = new Random();
                //    int RandNo = rand.Next(0, 2);

                //    if (RandNo == 0)
                //    {
                //        RandNo = 1;
                //    }
                //    else if (RandNo == 1)
                //    {
                //        RandNo = 3;
                //    }

                //    direction[i] = RandNo;
                //}



                //if ((ShorelineAngle[i] < 0.3926991) && (ShorelineAngle[i] >= -0.3926991))  // +-22.5
                //{
                //    direction[i] = 1;         // Up
                //}
                //else if ((ShorelineAngle[i] < -0.3926991) && (ShorelineAngle[i] >= -1.178097))  // -22.5^o - -67.5^o
                //{
                //    direction[i] = 1;         // Top Right
                //}
                //else if ((ShorelineAngle[i] < -1.178097) && (ShorelineAngle[i] >= -1.9634954)) // -67.5^o - -112.5^o  
                //{
                //    direction[i] = 3;         // Right
                //}
                //else if ((ShorelineAngle[i] < -1.9634954) && (ShorelineAngle[i] >= -2.7488936)) // -112.5^o - -157.5^o
                //{
                //    direction[i] = 3;         // Bottom Right
                //}
                //else if (((ShorelineAngle[i] < -2.7488936) && (ShorelineAngle[i] >= -3.14159)) || ((ShorelineAngle[i] <= 3.14159) && (ShorelineAngle[i] >= 2.7488936))) // (=-)157.5^o - 180^o
                //{
                //    direction[i] = 5;         // Bottom
                //}
                //else if ((ShorelineAngle[i] < 2.7488936) && (ShorelineAngle[i] >= 1.9634954))   // 157.5^o - 112.5^o
                //{
                //    direction[i] = 7;         // Bottom Left
                //}
                //else if ((ShorelineAngle[i] < 1.9634954) && (ShorelineAngle[i] >= 1.178097))    // 112.5^o - 67.5^o
                //{
                //    direction[i] = 7;         // Left
                //}
                //else if ((ShorelineAngle[i] < 1.178097) && (ShorelineAngle[i] >= 0.3926991))    // 67.5^o - 22.5^o
                //{
                //    direction[i] = 1;        // Top Left
                //}

                //if ((ShorelineAngle[i] > -0.785398) && (ShorelineAngle[i] < 0.785398) || (ShorelineAngle[i] == -0.785398) || (ShorelineAngle[i] == -2.35619)) // 0.785...radians = 45o 
                //{
                //    direction[i] = 1;       // Up
                //}
                //else if ((ShorelineAngle[i] < -0.785398) && (ShorelineAngle[i] > -2.35619) || (ShorelineAngle[i] == 2.35619))
                //{
                //    direction[i] = 3;       // Right
                //}
                //else if (((ShorelineAngle[i] < -2.35619) && (ShorelineAngle[i] > -3.14159)) || ((ShorelineAngle[i] < 3.14159) && (ShorelineAngle[i] > 2.35619))) // 3.141...radians = 180o
                //{
                //    direction[i] = 5;       // Down
                //}
                //else if ((ShorelineAngle[i] < 2.35619) && (ShorelineAngle[i] > 0.785398) || (ShorelineAngle[i] == 0.785398)) // 2.35... radians = 135o
                //{
                //    direction[i] = 7;       // Left
                //}
                //else if ((ShorelineAngle[i] == 0.785398) || (ShorelineAngle[i] == -0.785398) || (ShorelineAngle[i] == 2.35619) || (ShorelineAngle[i] == -2.35619))
                //{
                //    Random rand = new Random();
                //    int RandNo = rand.Next(1, 5);

                //    ShorelineAngle[i] = RandNo;
                //}

                //count[i] = 0;
                //TotalX = 0;
                //TotalY = 0;
                //XY = 0;
                //Xsq = 0;
                //Ysq = 0;

                //XY += ((count[i] + 1) * CellWidth) * (TElevationDomain[X[i], Y[i]]);
                //Xsq += Math.Pow(((count[i] + 1) * CellWidth), 2);
                //Ysq += Math.Pow((TElevationDomain[X[i], Y[i]]), 2);
                //TotalY += TElevationDomain[X[i], Y[i]];
                //TotalX += (count[i] + 1) * CellWidth;
                //count[i]++;

                //    // Average Shoreface Slope
                //    if (direction[i] == 1)
                //    {
                //        k = Y[i] + 1;

                //        while (k < ymax && AboveWater[X[i], k] == 0)
                //        {
                //            XY += ((count[i] + 1) * CellWidth) * (TElevationDomain[X[i], k]);
                //            Xsq += Math.Pow(((count[i] + 1) * CellWidth), 2);
                //            Ysq += Math.Pow((TElevationDomain[X[i], k]), 2);
                //            TotalY += TElevationDomain[X[i], k];
                //            TotalX += (count[i] + 1) * CellWidth;
                //            k++;
                //            count[i]++;
                //        }
                //    }

                //    else if (direction[i] == 2)
                //    {
                //        j = X[i] + 1;
                //        k = Y[i] + 1;

                //        while (j < pbEnd && j >= 0 && k >= 0 && k < ymax && AboveWater[j, k] == 0)
                //        {
                //            XY += ((count[i] + 1) * CellWidth) * (TElevationDomain[j, k]);
                //            Xsq += Math.Pow(((count[i] + 1) * CellWidth), 2);
                //            Ysq += Math.Pow((TElevationDomain[j, k]), 2);
                //            TotalY += TElevationDomain[j, k];
                //            TotalX += (count[i] + 1) * CellWidth;
                //            j++;
                //            k++;
                //            count[i]++;
                //        }
                //    }

                //    else if (direction[i] == 3)
                //    {
                //        j = X[i] + 1;

                //        while (j < pbEnd && AboveWater[j, Y[i]] == 0)
                //        {
                //            XY += ((count[i] + 1) * CellWidth) * (TElevationDomain[j, Y[i]]);
                //            Xsq += Math.Pow(((count[i] + 1) * CellWidth), 2);
                //            Ysq += Math.Pow((TElevationDomain[j, Y[i]]), 2);
                //            TotalY += TElevationDomain[j, Y[i]];
                //            TotalX += (count[i] + 1) * CellWidth;
                //            j++;
                //            count[i]++;

                //            if (j == pbEnd - 1)
                //            {
                //                j = 0;
                //            }
                //        }
                //    }

                //    else if (direction[i] == 4)
                //    {
                //        j = X[i] + 1;
                //        k = Y[i] - 1;

                //        while (j < pbEnd && j >= 0 && k >= 0 && k < ymax && AboveWater[j, k] == 0)
                //        {
                //            XY += ((count[i] + 1) * CellWidth) * (TElevationDomain[j, k]);
                //            Xsq += Math.Pow(((count[i] + 1) * CellWidth), 2);
                //            Ysq += Math.Pow((TElevationDomain[j, k]), 2);
                //            TotalY += TElevationDomain[j, k];
                //            TotalX += (count[i] + 1) * CellWidth;
                //            j++;
                //            k--;
                //            count[i]++;
                //        }
                //    }
                //    else if (direction[i] == 5)
                //    {
                //        j = Y[i] - 1;

                //        while (j >= 0 && AboveWater[X[i], j] == 0)
                //        {
                //            XY += ((count[i] + 1) * CellWidth) * (TElevationDomain[X[i], j]);
                //            Xsq += Math.Pow(((count[i] + 1) * CellWidth), 2);
                //            Ysq += Math.Pow((TElevationDomain[X[i], j]), 2);
                //            TotalY += TElevationDomain[X[i], j];
                //            TotalX += (count[i] + 1) * CellWidth;
                //            j--;
                //            count[i]++;
                //        }
                //    }
                //    else if (direction[i] == 6)
                //    {
                //        j = X[i] - 1;
                //        k = Y[i] - 1;

                //        while (j < pbEnd && j >= 0 && k >= 0 && k < ymax && AboveWater[j, k] == 0)
                //        {
                //            XY += ((count[i] + 1) * CellWidth) * (TElevationDomain[j, k]);
                //            Xsq += Math.Pow(((count[i] + 1) * CellWidth), 2);
                //            Ysq += Math.Pow((TElevationDomain[j, k]), 2);
                //            TotalY += TElevationDomain[j, k];
                //            TotalX += (count[i] + 1) * CellWidth;
                //            j--;
                //            k--;
                //            count[i]++;
                //        }
                //    }
                //    else if (direction[i] == 7)
                //    {
                //        j = X[i] - 1;

                //        while (j >= 0 && AboveWater[j, Y[i]] == 0)
                //        {
                //            XY += ((count[i] + 1) * CellWidth) * (TElevationDomain[j, Y[i]]);
                //            Xsq += Math.Pow(((count[i] + 1) * CellWidth), 2);
                //            Ysq += Math.Pow((TElevationDomain[j, Y[i]]), 2);
                //            TotalY += TElevationDomain[j, Y[i]];
                //            TotalX += (count[i] + 1) * CellWidth;
                //            j--;
                //            count[i]++;

                //            if (j == 0)
                //            {
                //                j = pbEnd - 1;
                //            }
                //        }
                //    }
                //    else if (direction[i] == 8)
                //    {
                //        j = X[i] - 1;
                //        k = Y[i] + 1;

                //        while (j < pbEnd && j >= 0 && k >= 0 && k < ymax && AboveWater[j, k] == 0)
                //        {
                //            XY += ((count[i] + 1) * CellWidth) * (TElevationDomain[j, k]);
                //            Xsq += Math.Pow(((count[i] + 1) * CellWidth), 2);
                //            Ysq += Math.Pow((TElevationDomain[j, k]), 2);
                //            TotalY += TElevationDomain[j, k];
                //            TotalX += (count[i] + 1) * CellWidth;
                //            j--;
                //            k++;
                //            count[i]++;
                //        }
                //    }

                //    localSFS[i] = Math.Abs((count[i] * (XY) - (TotalX) * (TotalY)) / (count[i] * (Xsq) - (Math.Pow(TotalX, 2))));

                //    count[i] = 0;

                //    if (direction[i] == 1)  // Top
                //    {
                //        int n = 1;
                //        int s = 1;

                //        while ((Y[i] + s < ymax - 1) && (AboveWater[X[i], Y[i] + s] == 0))
                //        {
                //            n++;
                //            s++;
                //        }

                //        count[i] = n;

                //    }
                //    if (direction[i] == 2)  // Top Right
                //    {
                //        int n = 1;
                //        int s = 1;

                //        while ((X[i] + s < pbEnd - 1) && (Y[i] + s < ymax - 1) && (AboveWater[X[i] + s, Y[i] + s] == 0))
                //        {
                //            n++;
                //            s++;
                //        }

                //        count[i] = n;
                //    }
                //    if (direction[i] == 3)  // Right
                //    {
                //        int n = 1;
                //        int s = 1;

                //        while ((X[i] + s < pbEnd - 1) && (AboveWater[X[i] + s, Y[i]] == 0))
                //        {
                //            n++;
                //            s++;
                //        }

                //        count[i] = n;
                //    }
                //    if (direction[i] == 4)  // Bottom Right
                //    {
                //        int n = 1;
                //        int s = 1;

                //        while ((X[i] + s < pbEnd - 1) && (Y[i] - s > 1) && (AboveWater[X[i] + s, Y[i] - s] == 0))
                //        {
                //            n++;
                //            s++;
                //        }

                //        count[i] = n;
                //    }
                //    if (direction[i] == 5)  // Bottom
                //    {
                //        int n = 1;
                //        int s = 1;

                //        while ((Y[i] - s > 1) && (AboveWater[X[i], Y[i] - s] == 0))
                //        {
                //            n++;
                //            s++;
                //        }

                //        count[i] = n;
                //    }
                //    if (direction[i] == 6)  // Bottom Left
                //    {
                //        int n = 1;
                //        int s = 1;

                //        while ((X[i] - s > 1) && (Y[i] - s > 1) && (AboveWater[X[i] - s, Y[i] - s] == 0))
                //        {
                //            n++;
                //            s++;
                //        }

                //        count[i] = n;
                //    }
                //    if (direction[i] == 7)  // Left
                //    {
                //        int n = 1;
                //        int s = 1;

                //        while ((X[i] - s > 1) && (AboveWater[X[i] - s, Y[i]] == 0))
                //        {
                //            n++;
                //            s++;
                //        }

                //        count[i] = n;
                //    }
                //    if (direction[i] == 8)  // Top Left
                //    {
                //        int n = 1;
                //        int s = 1;

                //        while ((X[i] - s > 1) && (Y[i] + s < ymax - 1) && (AboveWater[X[i] - s, Y[i] + s] == 0))
                //        {
                //            n++;
                //            s++;
                //        }

                //        count[i] = n;

                //    }

                int numstep = 1;
            double extraAmount = 0.1;

            //newdirection:

                // How many cells out does the slope extend (only to a dip in the coastline)
                if (direction[i] == 1)  // Top
                {
                    int n = 1;
                    int s = 1;

                    while ((Y[i] + s < ymax - 1) && (TElevationDomain[X[i], Y[i] + s] <= TElevationDomain[X[i], Y[i] + (s - numstep)] + extraAmount) && (numCells[i] < MaxDist) && AboveWater[X[i], Y[i] + s] == 0)
                    {
                        n++;
                        s++;
                    }

                    numCells[i] = n;
                }
                else if (direction[i] == 2)  // Top Right
                {
                    int n = 1;
                    int s = 1;

                    while ((X[i] + s < pbEnd - 1) && (Y[i] + s < ymax - 1) && (TElevationDomain[X[i] + s, Y[i] + s] <= TElevationDomain[X[i] + (s - numstep), Y[i] + (s - numstep)] + extraAmount) && AboveWater[X[i] + s, Y[i] + s] == 0)
                    {
                        n++;
                        s++;
                    }

                    numCells[i] = n;
                }
                else if (direction[i] == 3)  // Right
                {
                    //if (AboveWater[X[i] + 1, Y[i]] == 1)
                    //{
                    //    direction[i] = 1;
                    //    goto newdirection;
                    //}

                    int n = 1;
                    int s = 1;

                    int xHolder = X[i];
                    int breakflag = 0;

                    //if (AboveWater[X[i] + 1, Y[i]] == 1)
                    //{
                    //    Y[i] = Y[i] + 1;
                    //}

                    while (n < MaxDist && breakflag == 0)
                    {
                        if (xHolder + s > pbEnd - 1)
                        {
                            xHolder = 0;
                            int pbIt = -2;

                            for (s = 0; (s < 2) && (n < MaxDist); s++)
                            {
                                if ((TElevationDomain[xHolder + s, Y[i]] <= TElevationDomain[pbEnd + pbIt, Y[i]] + extraAmount) && AboveWater[xHolder + s, Y[i]] == 0)
                                {
                                    n++;
                                    pbIt++;
                                }
                                else
                                {
                                    breakflag = 1;
                                    break;

                                }
                            }
                        }
                        else if ((TElevationDomain[xHolder + s, Y[i]] <= TElevationDomain[xHolder + (s - numstep), Y[i]] + extraAmount) && AboveWater[xHolder + s, Y[i]] == 0)
                        {
                            n++;
                            s++;
                        }
                        else
                        {
                            break;
                        }
                    }
                    numCells[i] = n;

                    //if (numCells[i] < 5)
                    //{
                    //    direction[i] = 1;
                    //    goto newdirection;
                    //}

                    breakflag = 0;
                }
                else if (direction[i] == 4)  // Bottom Right
                {
                    int n = 1;
                    int s = 1;

                    while ((X[i] + s < pbEnd - 1) && (Y[i] - s > 1) && (TElevationDomain[X[i] + s, Y[i] - s] <= TElevationDomain[X[i] + (s - numstep), Y[i] - (s - numstep)] + extraAmount) && AboveWater[X[i] + s, Y[i] - s] == 0)
                    {
                        n++;
                        s++;
                    }

                    numCells[i] = n;
                }
                else if (direction[i] == 5)  // Bottom
                {
                    int n = 1;
                    int s = 1;


                    while ((Y[i] - s > 1) && (TElevationDomain[X[i], Y[i] - s] <= TElevationDomain[X[i], Y[i] - (s - numstep)] + extraAmount) && AboveWater[X[i], Y[i] - s] == 0)
                    {
                        n++;
                        s++;
                    }

                    numCells[i] = n;

                    //if (numCells[i] < 5)
                    //{
                    //    direction[i] = 3;
                    //    goto newdirection;
                    //}
                }
                else if (direction[i] == 6)  // Bottom Left
                {
                    int n = 1;
                    int s = 1;

                    while ((X[i] - s > 1) && (Y[i] - s > 1) && (TElevationDomain[X[i] - s, Y[i] - s] <= TElevationDomain[X[i] - (s - numstep), Y[i] - (s - numstep)] + extraAmount) && AboveWater[X[i] - s, Y[i] - s] == 0)
                    {
                        n++;
                        s++;
                    }

                    numCells[i] = n;
                }
                else if (direction[i] == 7)  // Left
                {
                    //if (AboveWater[X[i] - 1, Y[i]] == 1)
                    //{
                    //    direction[i] = 1;
                    //    goto newdirection;
                    //}

                    int n = 1;
                    int s = 1;

                    int xHolder = X[i];
                    int breakflag = 0;

                    //if  (AboveWater[X[i] - 1, Y[i]] == 1)
                    //{
                    //     Y[i] = Y[i] + 1;
                    //}

                    while (n < MaxDist && breakflag == 0)
                    {
                        if (xHolder - s < 0)
                        {
                            xHolder = pbEnd - 1;
                            int pbIt = 1;

                            for (s = 0; (s < 2) && (n < MaxDist); s++)
                            {
                                if ((TElevationDomain[xHolder - s, Y[i]] <= TElevationDomain[0 + pbIt, Y[i]] + extraAmount) && AboveWater[xHolder - s, Y[i]] == 0)
                                {
                                    n++;
                                    pbIt--;
                                }
                                else
                                {
                                    breakflag = 1;
                                    break;

                                }
                            }
                        }
                        else if ((TElevationDomain[xHolder - s, Y[i]] <= TElevationDomain[(xHolder - s) + numstep, Y[i]] + extraAmount) && AboveWater[xHolder - s, Y[i]] == 0)
                        {
                            n++;
                            s++;
                        }
                        else
                        {
                            break;
                        }
                    }

                    numCells[i] = n;

                    //if (numCells[i] < 5)
                    //{
                    //    direction[i] = 1;
                    //    goto newdirection;
                    //}

                    breakflag = 0;
                }
                else if (direction[i] == 8)  // Top Left
                {
                    int n = 1;
                    int s = 1;

                    while ((X[i] - s > 1) && (Y[i] + s < ymax - 1) && (TElevationDomain[X[i] - s, Y[i] + s] <= TElevationDomain[X[i] - (s - numstep), Y[i] + (s - numstep)] + extraAmount) && AboveWater[X[i] - s, Y[i] + s] == 0)
                    {
                        n++;
                        s++;
                    }

                    numCells[i] = n;
                }

                if (numCells[i] > MaxDist)
                {
                    numCells[i] = MaxDist;
                }
            }
        }


        // Sources and Sinks
        void DoSink()
        {
            // Empties of sand any cell that has been designated a sink 

            int s, i;
            int foundOne = 0;

            if (HaveSinks == 0 || RandZeroToOne() > Sinkiness)
            {
                return;
            }

            if (ColumnSinks == 1)
            // Treat sink as any beach cell at a particular y-value             
            {
                for (s = 0; s < NumSinks; s++)
                {
                    for (i = 0; i < MaxBeachLength; i++)
                    {
                        if (X[i] == SinkX[s])
                        {
                            //PercentFullSand[X[i], Y[i]] = 0.0;
                            Volume[X[i], Y[i]] = 0.0;
                            foundOne = 1;
                        }
                    }
                }
            }
            else
            {
                // Treat sink as a specific cell; empty it if it is on the beach
                for (s = 0; s < NumSinks; s++)
                {
                    for (i = 0; i < MaxBeachLength; i++)
                    {
                        if (X[i] == SinkX[s] && Y[i] == SinkY[s])
                        {
                            //PercentFullSand[X[i], Y[i]] = 0.0;
                            Volume[X[i], Y[i]] = 0.0;
                            foundOne = 1;
                        }
                    }
                }
            }
        }

        void DoSource()
        {
            // Adds sediment from external sources to specified cells

            int s, i;
            int foundOne = 0;
            double sandvol;

            if (ColumnSources == 1)
            // Treat source as any beach cell at a particular y-value
            {
                for (s = 0; s < NumSources; s++)
                {
                    for (i = 0; i < MaxBeachLength; i++)
                    {
                        if (X[i] == SourceX[s])
                        {
                            //find initial cell volume from PercentFullSand

                            //PercentFullSand[X[i], Y[i]] = 1;
                            Volume[X[i], Y[i]] += 0.001;
                            foundOne = 1;
                        }
                    }
                }
            }

            else
            {
                // Treat source as a specific cell; add some sediment if it is on the beach
                for (s = 0; s < NumSources; s++)
                {
                    for (i = 0; i < MaxBeachLength; i++)
                    {
                        if (X[i] == SourceX[s] && Y[i] == SourceY[s])
                        {
                            ////find initial cell volume from PercentFullSand
                            //sandvol = (PercentFullSand[X[i], Y[i]] * 2500);

                            ////add source sand
                            //sandvol += 100;

                            ////calculate new PercentFullSand
                            //PercentFullSand[X[i], Y[i]] = (sandvol / 2500);
                            //foundOne = 1;

                            // Little fudgey, need to work this out better later
                            Volume[X[i], Y[i]] += (5 * CellWidth * CellWidth);
                            foundOne = 1;
                        }
                    }
                }
            }
        }
        


        //Shadow
        void ShadowSweep()
        {
        // Moves along beach and tests to see if cells are in shadow        
        // This function will use and determine the Global array:  InShadow[]   
        // This function will use and adjust the variable:   ShadowYMax 
        // This function will use but not adjust the variable:  TotalBeachCells 
        // Find maximum extent of beach to use as a limit for shadow searching
        // ShadowYMax = XMaxBeach(ShadowYMax) + 3; 
        // if(ShadowYMax > Xmax) ShadowYMax = Xmax; RCL 
        // Determine if beach cells are in shadow
            
            int i;

            for (i = 0;  i <= TotalBeachCells; i++)
            {
                InShadow[i] = FindIfInShadow(X[i], Y[i], ShadowYMax);
            }

            //ShadowSweep_domain();
        }

        char FindIfInShadow(int xin, int yin, int ShadMax)
        {
             //Function to determine if particular cell xin,yin is in shadow        
             //Returns a character 'y' or 'n' to indicate               
             //This function will use but not affect the global arrays:             
             //AllBeach[][] and PercentFull[][]             
             //This function refers to global variables:  WaveAngle, ShadowStepDistance

            double xdistance, ydistance;
            int xcheck = xin;
            int ycheck = yin;
            int iteration = 1;

            while ((ycheck < ShadMax) && (xcheck > -1) && (xcheck < (pbEnd)))
            {
                // Find a cell along the projection line moving against wave direction
                ydistance = iteration * ShadowStepDistance * Math.Cos(WaveAngle);
                ycheck = yin + (int)Math.Round(ydistance);

                xdistance = -iteration * ShadowStepDistance * Math.Sin(WaveAngle);
                xcheck = xin + (int)Math.Round(xdistance);

                if (ycheck >= ymax - 1 || xcheck >= pbEnd - 1)
                {
                    return 'n';
                }

                if (ycheck < 0 || xcheck < 0)
                {
                    return 'n';
                }

                if ((AboveWater[xcheck, ycheck] == 1)
                    && (((ycheck + 1) > (yin + (AboveWater[xin, yin]) + Math.Abs((xcheck - xin) / Math.Tan(WaveAngle)))))
                    && (xcheck > -1) && (xcheck < pbEnd - 1))
                {
                    return 'y';
                }

                // Compare a partially full cell's x - distance to a line projected from the starting beach cell's x-distance
                // This assumes that beach projection is in x-direction (not too bad)
                // RCL this could be contributing to the jaggedness...need to take into account the way it's facingor could just ignore partially full cells completely...      

                iteration++;
            }

            // No shadow was found
            return 'n';

            //int Shadow_direction = -9999;                                           // 1 = left, 2 = top left, 3 = top, 4 = top right, 5 = right

            //if (WaveAngle >= 0 && WaveAngle <= 0.261799388)
            //{
            //    Shadow_direction = 1;
            //}
            //else if (WaveAngle > 0.261799388 && WaveAngle <= 1.309)
            //{
            //    Shadow_direction = 2;
            //}
            //else if ((WaveAngle > 1.309 && WaveAngle <= 1.6) || (WaveAngle > -1.6 && WaveAngle < -1.309))
            //{
            //    Shadow_direction = 3;
            //}
            //else if (WaveAngle >= -1.309 && WaveAngle < -0.261799)
            //{
            //    Shadow_direction = 4;
            //}
            //else if (WaveAngle >= -0.261799 && WaveAngle <= 0)
            //{
            //    Shadow_direction = 5;
            //}
            //else
            //{

            //}

            //int a = 1;
            //int flag = 0;

            //if (Shadow_direction == 1)
            //{
            //    while (X[xin] - a > 0 && flag == 0)
            //    {
            //        if (AboveWater[X[xin] - a, Y[yin]] == 1)
            //        {
            //            flag = 1;
            //        }
            //        a++;
            //    }
            //}
            //else if (Shadow_direction == 2)
            //{
            //    while (X[xin] - a > 0 && Y[yin] + a < ymax && flag == 0)
            //    {
            //        if (AboveWater[X[xin] - a, Y[yin] + a] == 1)
            //        {
            //            flag = 1;
            //        }
            //        a++;
            //    }
            //}
            //else if (Shadow_direction == 3)
            //{
            //    a += 2;

            //    while (Y[yin] + a < ymax && flag == 0)
            //    {
            //        if (AboveWater[X[xin], Y[yin] + a] == 1)
            //        {
            //            flag = 1;
            //        }
            //        a++;
            //    }
            //}
            //else if (Shadow_direction == 4)
            //{
            //    while (X[xin] + a > 0 && Y[yin] + a < ymax && flag == 0)
            //    {
            //        if (AboveWater[X[xin] + a, Y[yin] + a] == 1)
            //        {
            //            flag = 1;
            //        }
            //        a++;
            //    }
            //}
            //else if (Shadow_direction == 5)
            //{
            //    while (X[xin] + a > 0 && flag == 0)
            //    {
            //        if (AboveWater[X[xin] + a, Y[yin]] == 1)
            //        {
            //            flag = 1;
            //        }
            //        a++;
            //    }
            //}

            //if (flag == 1)
            //{
            //    return 'y';
            //}

            //return 'n';

        }

        void ShadowSweep_domain()
        {
            // Moves along beach and tests to see if cells are in shadow        
            // This function will use and determine the Global array:  InShadow[]   
            // This function will use and adjust the variable:   ShadowYMax 
            // This function will use but not adjust the variable:  TotalBeachCells 
            // Find maximum extent of beach to use as a limit for shadow searching
            // ShadowYMax = XMaxBeach(ShadowYMax) + 3; 
            // if(ShadowYMax > Xmax) ShadowYMax = Xmax; RCL 
            // Determine if beach cells are in shadow

            int i;

            Array.Clear(InShadow_domain, 0, InShadow_domain.Length);

            for (int x = 0; x < pbEnd; x++)
            {
                for (int y = 0; y < ymax; y++)
                {
                    {
                        InShadow_domain[x, y] = FindIfInShadow_domain(x, y, ShadowYMax);
                    }
                }
            }
        }

        double FindIfInShadow_domain(int xin, int yin, int ShadMax)
        {
            //Function to determine if particular cell xin,yin is in shadow         
            //Returns a character 'y' or 'n' to indicate                
            //This function will use but not affect the global arrays:          
            //AllBeach[][] and PercentFull[][]              
            //This function refers to global variables:  WaveAngle, ShadowStepDistance

            double xdistance, ydistance;
            int xcheck = xin;
            int ycheck = yin;
            int iteration = 1;

            while ((ycheck < ShadMax) && (xcheck > -1) && (xcheck < (pbEnd)))
            {
                // Find a cell along the projection line moving against wave direction
                ydistance = iteration * ShadowStepDistance * Math.Cos(WaveAngle);
                ycheck = yin + (int)Math.Round(ydistance);

                xdistance = -iteration * ShadowStepDistance * Math.Sin(WaveAngle);
                xcheck = xin + (int)Math.Round(xdistance);

                if (ycheck >= ymax - 1 || xcheck >= pbEnd - 1)
                {
                    return 0;
                }

                if (ycheck < 0 || xcheck < 0)
                {
                    return 0;
                }

                if ((AboveWater[xcheck, ycheck] == 1)
                    && (((ycheck + 1) > (yin + (AboveWater[xin, yin]) + Math.Abs((xcheck - xin) / Math.Tan(WaveAngle)))))
                    && (xcheck > -1) && (xcheck < pbEnd - 1))
                {
                    return 1;
                }

                // Compare a partially full cell's x - distance to a line projected from the starting beach cell's x-distance
                // This assumes that beach projection is in x-direction (not too bad)
                // RCL this could be contributing to the jaggedness...need to take into account the way it's facingor could just ignore partially full cells completely...      

                iteration++;
            }

            // No shadow was found
            return 0;

            //int Shadow_direction = -9999;                                           // 1 = left, 2 = top left, 3 = top, 4 = top right, 5 = right

            //if (WaveAngle >= 0 && WaveAngle <= 0.261799388)
            //{
            //    Shadow_direction = 1;
            //}
            //else if (WaveAngle > 0.261799388 && WaveAngle <= 1.309)
            //{
            //    Shadow_direction = 2;
            //}
            //else if ((WaveAngle > 1.309 && WaveAngle <= 1.6) || (WaveAngle > -1.6 && WaveAngle < -1.309))
            //{
            //    Shadow_direction = 3;
            //}
            //else if (WaveAngle >= -1.309 && WaveAngle < -0.261799)
            //{
            //    Shadow_direction = 4;
            //}
            //else if (WaveAngle >= -0.261799 && WaveAngle <= 0)
            //{
            //    Shadow_direction = 5;
            //}
            //else
            //{

            //}

            //int a = 1;
            //int flag = 0;

            //if (Shadow_direction == 1)
            //{
            //    while (X[xin] - a > 0 && flag == 0)
            //    {
            //        if (AboveWater[X[xin] - a, Y[yin]] == 1)
            //        {
            //            flag = 1;
            //        }
            //        a++;
            //    }
            //}
            //else if (Shadow_direction == 2)
            //{
            //    while (X[xin] - a > 0 && Y[yin] + a < ymax && flag == 0)
            //    {
            //        if (AboveWater[X[xin] - a, Y[yin] + a] == 1)
            //        {
            //            flag = 1;
            //        }
            //        a++;
            //    }
            //}
            //else if (Shadow_direction == 3)
            //{
            //    a += 2;

            //    while (Y[yin] + a < ymax && flag == 0)
            //    {
            //        if (AboveWater[X[xin], Y[yin] + a] == 1)
            //        {
            //            flag = 1;
            //        }
            //        a++;
            //    }
            //}
            //else if (Shadow_direction == 4)
            //{
            //    while (X[xin] + a > 0 && Y[yin] + a < ymax && flag == 0)
            //    {
            //        if (AboveWater[X[xin] + a, Y[yin] + a] == 1)
            //        {
            //            flag = 1;
            //        }
            //        a++;
            //    }
            //}
            //else if (Shadow_direction == 5)
            //{
            //    while (X[xin] + a > 0 && flag == 0)
            //    {
            //        if (AboveWater[X[xin] + a, Y[yin]] == 1)
            //        {
            //            flag = 1;
            //        }
            //        a++;
            //    }
            //}

            //if (flag == 1)
            //{
            //    return 'y';
            //}

            //return 'n';

        }




        // Calculate Overwash
        void CheckOverwashSweep()
        {
            // Just a loop to call overwash check founction CheckOverwash
            // Nothing done here, but can be down when CheckOVerwash is called

            int i, ii;
            int sweepsign;

            if (RandZeroToOne() * 2 > 1)
            {
                sweepsign = 1;
            }
            else
            {
                sweepsign = 0;
            }

            OWflag = 0;

            for (i = 0; i < TotalBeachCells - 1; i++)
            {
                if (sweepsign == 1)
                {
                    ii = i;
                }
                else
                {
                    ii = TotalBeachCells - 1 - i;
                }

                // To do test shoreline should be facing seaward                
                // don't worry about shadow here, as overwash is not set to a time scale with AST

                if ((Math.Abs(SurroundingAngle[ii]) < (OverwashLimit / radtodeg)) && (InShadow[ii] == 'n'))
                {
                    CheckOverwash(ii);
                }
            }
        }

        void CheckOverwash(int icheck)
        {
            // Step back pixelwise in direction of SurroundingAngle[] to check 'needage' (?)
            // icheck is passed from CheckOverwashSweep() and is the index of the shoreline cell being checked for overwash
            // Calls DoOverwash(). 'x' and 'y' hold real-space (floating point) values, and will be mapped onto integer array

            double slope;                   // slope of zero goes staight back 
            int xsign;                      // holder for going left or right alongshore 
            double x, y;                    // holders for 'real' location of x and y 
            double xin, yin;                // starting 'real' locations 
            int xtest, ytest;               // cell looking at 
            double xint, yint;              // intercepts of overwash line in overwashable cell 
            int NextXInt, NextYInt;         // holder vairables for cell to check 
            double Xdown, DistanceDown;     // when going to next x cell, what other values 
            double Yside, DistanceSide;     // when gpoing to next y cell,other values 
            double checkdistance;           // distance of checking line- minimum, not actual width, ends loop 
            double measwidth;               // actual barrier width between cells 
            int AllBeachFlag;               // flag to see if overwash line has passed over at least one AllBeach cell 

            // convert angle to a slope and the direction of steps 
            // note that for case of shoreline, positive angle will be minus y direcyion 

            if (SurroundingAngle[icheck] == 0.0)
            {
                // unlikely, but make sure no div by zero
                slope = 0.00001;
            }
            else if (Math.Abs(SurroundingAngle[icheck]) == 90.0)
            {
                slope = 9999.9;
            }
            else
            {
                slope = Math.Abs(Math.Tan(SurroundingAngle[icheck]));
            }

            if (SurroundingAngle[icheck] > 0)
            {
                xsign = 1; // check right
            }
            else
            {
                xsign = -1; // check left
            }

            if (AboveWater[X[icheck], Y[icheck] - 1] == 1               // if the cell below is all beach
                || ((AboveWater[X[icheck] - 1, Y[icheck]] == 1)         // or if the cell to the left is all beach
                && (AboveWater[X[icheck] + 1, Y[icheck]] == 1)))        // and the cell to the right is all beach
            // 'regular condition' 
            // plus 'stuck in the middle' situation (unlikely scenario)
            {
                yin = Y[icheck] + AboveWater[X[icheck], Y[icheck]];
                xin = X[icheck] + 0.5;
            }
            else if (AboveWater[X[icheck] - 1, Y[icheck]] == 1)  //if the cell to the left is all beach
            // on right side
            {
                yin = Y[icheck] + 0.5;
                xin = X[icheck] + AboveWater[X[icheck], Y[icheck]];
            }
            else if (AboveWater[X[icheck] + 1, Y[icheck]] == 1)
            // on left side
            {
                yin = Y[icheck] + 0.5;
                xin = X[icheck] + 1.0 - AboveWater[X[icheck], Y[icheck]];
            }
            else
            // underneath, no overwash
            {
                return;
            }

            x = xin;
            y = yin;
            checkdistance = 0;
            AllBeachFlag = 0;
            int countno = 0;

            while ((checkdistance < CritBWidth) && (x > 0) && (x < pbEnd) && (y > 1))
            {
                NextYInt = Convert.ToInt32(Math.Ceiling(y) - 1);

                if (xsign > 0)
                {
                    NextXInt = Convert.ToInt32((int)Math.Floor(x) + 1);
                }
                else
                {
                    NextXInt = Convert.ToInt32(Math.Ceiling(x - 1));
                }

                // Moving to next whole 'y' position, what is x position?
                Xdown = x + (y - NextYInt) * slope * xsign;
                DistanceDown = Raise(((Xdown - x) * (Xdown - x) + (NextYInt - y) * (NextYInt - y)), 0.5);

                // Moving to next whole 'x' position, what is y position?
                Yside = y - Math.Abs(NextXInt - x) / slope;
                DistanceSide = Raise(((NextXInt - x) * (NextXInt - x) + (Yside - y) * (Yside - y)), 0.5);


                if (DistanceDown < DistanceSide)
                // Next cell is the down cell
                {
                    y = NextYInt;
                    x = Xdown;
                    ytest = NextYInt - 1;
                    xtest = Convert.ToInt32(Math.Floor(x));
                }
                else
                // Next cell is the side cell
                {
                    y = Yside;
                    x = NextXInt;
                    ytest = Convert.ToInt32(Math.Floor(y));
                    xtest = Convert.ToInt32(x + (xsign - 1) / 2);
                }

                checkdistance = Raise(((y - yin) * (y - yin) + (x - xin) * (x - xin)), 0.5) * CellWidth;

                if (xtest >= 0 && ytest >= 0 && AboveWater[xtest, ytest] == 1)
                {
                    AllBeachFlag = 1;
                }

                if (xtest >= 0 && ytest >= 0 && (AllBeach[xtest, ytest] == 'n') && (AllBeachFlag == 1)) /*&& !(((Y[icheck] - ytest) > MaxFillCell) || (Math.Abs(xtest - X[icheck]) > MaxFillCell)))*/
                // if passed through an allbeach and a neighboring partial cell, jump out, only bad things follow
                {
                    return;
                }

                if (xtest >= 0 && ytest >= 0 && (AllBeach[xtest, ytest] == 0) && (AllBeachFlag == 1)) /*&& (ytest < Y[icheck]) && (((Y[icheck] - ytest) > MaxFillCell) || (Math.Abs(xtest - X[icheck]) > MaxFillCell)))*/
                // Looking for shore cells, but don't want immediate neighbors, and go backwards
                // Also mush pass though an allbeach cell along the way
                {

                    if (AboveWater[xtest, ytest + 1] == 1)
                    // 'regular condition' - UNDERNEATH, here
                    {
                        yint = (ytest + 1 - AboveWater[xtest, ytest]);
                        xint = xin + (yin - yint) * xsign * slope;

                        if ((xint > xtest + 1.0) || (xint < xtest))
                        // This cell isn't actually an overwash cell
                        {
                            measwidth = CritBWidth;
                        }
                        else
                        {
                            measwidth = CellWidth * Raise((yint - yin) * (yint - yin) + (xint - xin) * (xint - xin), 0.5);
                        }
                    }
                    else if (AboveWater[xtest - 1, ytest] == 1)
                    // On right side
                    {
                        xint = (xtest + AboveWater[xtest, ytest]);
                        yint = yin - Math.Abs(xin - xint) / slope;

                        if (yint < ytest)
                        // This cell isn't actually an overwash cell
                        {
                            measwidth = CritBWidth;
                        }
                        else
                        {
                            measwidth = CellWidth * Raise((yint - yin) * (yint - yin) + (xint - xin) * (xint - xin), 0.5);
                        }
                    }
                    else if (AboveWater[xtest + 1, ytest] == 1)
                    // on left side
                    {
                        xint = (xtest + 1 - AboveWater[xtest, ytest]);
                        yint = yin - Math.Abs(xin - xint) / slope;

                        if (yint < ytest)
                        // This cell isn't actually an overwash cell
                        {
                            measwidth = CritBWidth;
                        }
                        else
                        {
                            measwidth = CellWidth * Raise((yint - yin) * (yint - yin) + (xint - xin) * (xint - xin), 0.5);
                        }
                    }
                    else if (AboveWater[xtest, ytest - 1] == 1)
                    // 'regular condition' 
                    // plus 'stuck in the middle' situation
                    {
                        yint = (ytest + AboveWater[xtest, ytest]);
                        xint = xin + (yin - yint) * xsign * slope;

                        if ((xint > xtest + 1.0) || (xint < xtest))
                        // This cell isn't actually an overwash cell
                        {
                            measwidth = CritBWidth;
                        }
                        else
                        {
                            measwidth = CellWidth * Raise((yint - yin) * (yint - yin) + (xint - xin) * (xint - xin), 0.5);
                        }
                    }
                    else if (AboveWater[xtest, ytest] > 0)
                    // uh oh - not good situation, no allbeach on sides
                    // assume this is an empty cell
                    {
                        xint = x;
                        yint = y;

                        measwidth = CellWidth * Raise((yint - yin) * (yint - yin) + (xint - xin) * (xint - xin), 0.5);
                    }
                    else
                    // empty cell - oughta fill 'er up  - fill max barrier width
                    {
                        xint = x;
                        yint = y;
                        measwidth = CritBWidth - CellWidth;
                    }

                    checkdistance = measwidth;

                    if (measwidth < CritBWidth)
                    {
                        DoOverwash(X[icheck], Y[icheck], xtest, ytest, xint, yint, measwidth, icheck);

                        // jump out of loop
                        OWflag = 1;
                        return;
                    }


                }
                countno++;
            }
        }

        void DoOverwash(int xfrom, int yfrom, int xto, int yto, double xintto, double yintto, double widthin, int ishore)
        {
            // Given a cell where overwash is needed ,move sediment back
            // for 'true' overwash based on shoreline angles will change and use PercentFull[][] and AllBeach [][]

            double BBneed, delBB, delShore;
            double DepthBB;                     // holds effective backbarrier depth

            DepthBB = GetOverwashDepth(xto, yto, xintto, yintto, ishore);

            // Calculated value of most that backbarrier can move given geometry (true, non-iterative solution)

            if (DepthBB == DepthShoreface)
            {
                BBneed = MaxOver;
            }
            else
            {
                BBneed = (CritBWidth - widthin) / CellWidth / (1 - (DepthBB / DepthShoreface));
            }


            if (BBneed <= MaxOver)
            // do all overwash
            {
                delShore = BBneed * DepthBB / DepthShoreface;
                delBB = BBneed;
            }
            else
            // only do overwash to max change)
            {
                delShore = MaxOver * DepthBB / DepthShoreface;
                delBB = MaxOver;
            }

            Volume[xto, yto] += delBB * CellWidth * DepthShelf[xto, yto];
            Volume[xfrom, yfrom] -= delShore * CellWidth * DepthShelf[xfrom, yfrom];
        }

        double GetOverwashDepth(int xin, int yin, double xinfl, double yinfl, int ishore)
        {
            // Rountine finds corresponding overwash depths
            // OWType = 0 take the depth at neightbor to the backing cell
            // OWType = 1 geometric rule based upon distance from back to shoreline

            {
                int ydepth;
                double Depth;
                double BBDistance;              // Distance from backshore to next shore 
                double slope;                   // slope of zero goes staight back 
                int xsign;                      // holder for going left or right alongshore 
                double x, y;                    // holders for 'real' location of x and y 
                int xtest = 0;                  // cell looking at 
                int ytest = 0;                  // cell looking at 
                int NextXInt, NextYInt;         // holder variables for cell to check 
                double Xdown, DistanceDown;     // when going to next x cell, what other values 
                double Yside, DistanceSide;     // when gpoing to next y cell,other values 
                int BackFlag;                   // Flag to indicate if hit backbarrier 
                int Backi = -1;                 // i for backbarrier intersection 
                int i, j;                       // counters 
                int FoundFlag;                  // Backbarrier intersection flag 
                double AngleSin, AngleUsed;


                if (OWType == 0)
                // Use Cell Depths for overwash depths
                {
                    ydepth = yin;
                    //Depth = CellDepth[xin, ydepth];
                    Depth = TElevationCS[xin, ydepth];

                    while ((Depth < 0) && (ydepth > 0))
                    {
                        //Depth = CellDepth[xin, ydepth];
                        Depth = TElevationCS[xin, ydepth];
                        ydepth--;
                    }

                    if (Depth == DepthShoreface)
                    {
                        Depth = 6.0;
                    }

                    return Depth;

                }
                else if (OWType == 1)
                // Geometric relation to determine depth through intersection of shorefaces     
                // look in line determined by shoreline slope - reuse stepping function (again) 
                {
                    x = xinfl;
                    y = yinfl;

                    if (SurroundingAngle[ishore] == 0.0)
                    {
                        // unlikely, but make sure no div by zero
                        slope = 0.00001;
                    }
                    else if (Math.Abs(SurroundingAngle[ishore]) == 90.0)
                    {
                        slope = 9999.9;
                    }
                    else
                    {
                        slope = Math.Abs(Math.Tan(SurroundingAngle[ishore]));
                    }

                    BackFlag = 0;

                    if (SurroundingAngle[ishore] > 0)
                    {
                        xsign = 1;
                    }
                    else
                        xsign = -1;

                    while ((BackFlag == 0) && (x > 1) && (x < pbEnd) && (y > 1))
                    {
                        NextYInt = ((int)Math.Ceiling(y) - 1);

                        if (xsign > 0)
                        {
                            NextXInt = ((int)Math.Floor(x) + 1);
                        }
                        else
                        {
                            NextXInt = ((int)Math.Ceiling(x - 1));
                        }

                        // moving to next whole 'x' position, what is y position?
                        Xdown = x + (y - NextYInt) * slope * xsign;
                        DistanceDown = Raise(((Xdown - x) * (Xdown - x) + (NextYInt - y) * (NextYInt - y)), 0.5);

                        // moving to next whole 'y' position, what is x position?
                        Yside = y - Math.Abs(NextXInt - x) / slope;
                        DistanceSide = Raise(((NextXInt - x) * (NextXInt - x) + (Yside - y) * (Yside - y)), 0.5);

                        // next cell is the down cell
                        if (DistanceDown < DistanceSide)
                        {
                            y = NextYInt;
                            x = Xdown;
                            ytest = NextYInt - 1;
                            xtest = ((int)Math.Floor(x));
                        }
                        // next cell is the side cell
                        else
                        {
                            y = Yside;
                            x = NextXInt;
                            ytest = ((int)Math.Floor(y));
                            xtest = ((int)x + (xsign - 1) / 2);
                        }

                        if (AboveWater[xtest, ytest] > 0)
                        {
                            BackFlag = 1;
                        }
                    }

                    // Try to find the i for the cell found 
                    // If you have a better idea how to do this, go ahead

                    i = 2;
                    FoundFlag = 0;

                    while ((i < TotalBeachCells - 1) && (FoundFlag == 0))
                    {
                        if ((Y[i] == ytest) && (X[i] == xtest))
                        {
                            FoundFlag = 1;
                            Backi = i;
                        }

                        i++;
                    }


                    if (BackFlag == 0)
                    // The search for the backbarrier went out of bounds - not good, assume big = depthshoreface 
                    // Periodic B.C.'s should make this not so important                        
                    {
                        Depth = DepthShoreface;
                    }
                    else
                    {
                        BBDistance = Raise(((yinfl - ytest - AboveWater[xtest, ytest]) * (yinfl - ytest - AboveWater[xtest, ytest])) + ((xinfl - xtest - 0.5) * (xinfl - xtest - 0.5)), 0.5);

                        if (FoundFlag == 0)
                        // The backbarrier intersection isn't on the shoreline 
                        // Assume 1/2 of the length applies to this case 
                        {
                            Depth = BBDistance / 2 * ShorefaceSlope * CellWidth;
                        }
                        else
                        // Use the fancy geometry thing
                        {
                            AngleUsed = 0;

                            for (j = -1; j < 2; j++)
                            {
                                AngleUsed += SurroundingAngle[Backi + j];
                            }

                            AngleUsed = AngleUsed / 5;

                            if (Math.Abs(AngleUsed) > pi / 4.0)
                            {
                                AngleUsed = pi / 4.0;
                            }

                            AngleSin = Math.Sin(pi / 2.0 - Math.Abs(SurroundingAngle[ishore] + AngleUsed));

                            Depth = BBDistance * AngleSin / (1 + AngleSin);

                        }
                    }

                    if (Depth < OWMinDepth)
                    {
                        Depth = OWMinDepth;
                    }
                    else if (Depth > DepthShoreface)
                    {
                        Depth = DepthShoreface;
                    }

                    return Depth;
                }

                PauseRun(xin, yin, -1);
                return DepthShoreface;
            }
        }


        
        // Misc Equations
        static double copysign(double x, double y)
        {
            if (Math.Sign(x) != Math.Sign(y))
            {
                return x *= -1;
            }

            return x;
        }

        double Raise(double b, double e)
        {
        // Function calulates b to the e power. pow has problems if b <= 0
        // Note you can't use this at all when b is negative--it'll be wrong in cases when the answer returned should have been positive, as x^2 when x < 0.

            if (b > 0)
            {
                return Math.Pow(b, e);
            }
            else
            {
                PauseRun(-1, -1, -1);
                return 0;
            }
        }

        double RandZeroToOne()
        {
            // Returns a random number between zero and one

            Random rand = new Random();
            double RandNo = rand.Next(0, 1000);
            RandNo = ((RandNo + 1) / 1000);
            return RandNo;
        } 

        void ZeroVars()
        {
        // Resets all arrays recalculated at each time step to 'zero' conditions

            int z;
            int x,y;
           
            for (z = 0; z <= (MaxBeachLength-1); z++)
            {
                X[z] = -1;          
                Y[z] = -1;          
                XRock[z] = -1;
                YRock[z] = -1;
                XBehind[z] = -1;
                YBehind[z] = -1;
                XRockBehind[z] = -1;
                YRockBehind[z] = -1;
                InShadow[z] = '?';
                ShorelineAngle[z] = -999;
                UpWind[z] = '?';


                VolumeAcrossBorder[z] = 0.0;
                ActualVolumeAcross[z] = 0.0;
            }
        }
        
        

    }
}

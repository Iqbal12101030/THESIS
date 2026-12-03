 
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
        void load_DEM()
        {
            // DEM loaded from file
            if (StartFromFile == 'y')
            {
                //int x;
                //int i = 0, j = 0, k = 0;
                //int y = xDisplayStart - 1;
                //string Original_DEM = "INPUT_FILES/CEM_PertShort.dat";
                                
                //StreamReader read_originalDEM = new StreamReader(Original_DEM);

                //string[] fileTrimmed_Original = new string[xmax * (ymax * 3)];
                //string fileContent_DEMOriginal = File.ReadAllText(Original_DEM);
                //fileContent_DEMOriginal = fileContent_DEMOriginal.Replace("\r\n", " ");
                //fileContent_DEMOriginal = Regex.Replace(fileContent_DEMOriginal, @"\s+", " ");
                //string[] fileSplit_DEMOriginal = fileContent_DEMOriginal.Split(' ');

                //if (!File.Exists(Original_DEM))
                //{
                //    return;
                //}

                //// Remove headers from array
                //for (i = 12; i < fileSplit_DEMOriginal.Length - 1; i++)
                //{
                //    fileTrimmed_Original[j] = fileSplit_DEMOriginal[i];              
                //    j++;
                //}

                //k = 0;

                //// Create TypeOfRock Array
                //for (y = ymax - 1; y >= 0; y--)
                //{
                //    for (x = xDisplayStart; x < xDisplayEnd; x++)
                //    {
                //        TypeOfRock[x, y] = Convert.ToChar(fileTrimmed_Original[k]);
                //        k++;
                //    }
                //}

                //// Create PercentFullRock Array
                //for (y = ymax - 1; y >= 0; y--)
                //{
                //    for (x = xDisplayStart; x < xDisplayEnd; x++)
                //    {
                //        PercentFullRock[x, y] = Convert.ToDouble(fileTrimmed_Original[k]);

                //        if (PercentFullRock[x, y] >= 1.0)
                //        {
                //            AllRock[x, y] = 1;
                //        }
                //        else
                //        {
                //            AllRock[x, y] = 0;
                //        }

                //        k++;
                //    }
                //}

                //// Create PercentFullSand Array
                //for (y = ymax - 1; y >= 0; y--)
                //{
                //    for (x = xDisplayStart; x < xDisplayEnd; x++)
                //    {
                //        PercentFullSand[x, y] = Convert.ToDouble(fileTrimmed_Original[k]);

                //        if ((PercentFullSand[x, y] + PercentFullRock[x, y]) >= MaxFillCell)
                //        {
                //            AllBeach[x, y] = 1;
                //        }
                //        else
                //        {
                //            AllBeach[x, y] = 0;
                //        }

                //        k++;
                //    }
                //}

                //read_originalDEM.Close();
            }
            // Computer Generated DEM
                //CM - need to sort out elevation if computer-generated file is created!
            else if (StartFromFile == 'n')
            {
                InitConds();

                //if (InitialPert == 1)
                //{
                //    InitPert();
                //}
            }

            // Depth to ContinentalShelf (DepthShelf)           
            int r, s;
            for (s = ymax - 1; s >= 0; s--)
            {
                for (r = xDisplayStart; r < xDisplayEnd; r++)
                {
                    Depth = InitialDepth + ((s - InitBeach) * CellWidth * ShelfSlope);
                    Distance = Depth / (ShorefaceSlope - ShelfSlope /** Math.Cos(ShorelineAngle[i])*/);
                    Yintercept = s + Distance /** Math.Cos(ShorelineAngle[i])*/ / CellWidth;

                    DepthShelf[r, s] = Depth;

                    if (DepthShelf[r, s] < DepthShoreface)
                    {
                        DepthShelf[r, s] = DepthShoreface;
                    }
                }
            }


            // Max domain depth (reference point)
            maxDomainDepth = DepthShelf[xDisplayEnd - 1, ymax - 1];


            // Create Elevaition Array
            string DEMFilePath = "INPUT_FILES/Paper_coast_4.txt";
            string fileContent_DEM = File.ReadAllText(DEMFilePath);
            fileContent_DEM = fileContent_DEM.Replace("\r\n", " ");
            fileContent_DEM = Regex.Replace(fileContent_DEM, @"\s+", " ");
            string[] fileSplit_DEM = fileContent_DEM.Split(' ');


            // Elevation (positive) and water depth (negative) array
            int m = 12;
            int a,b;
            for (b = ymax - 1; b >= 0; b--)
            {
                for (a = xDisplayStart; a < xDisplayEnd; a++)
                {
                    if (Convert.ToDouble(fileSplit_DEM[m]) > 0)
                    {
                        Elevation[a, b] = Convert.ToDouble(fileSplit_DEM[m]);
                        WaterDepth0[a, b] = 0;                        
                    }
                    else
                    {
                        Elevation[a, b] = 0;
                        WaterDepth0[a, b] = Convert.ToDouble(fileSplit_DEM[m]) * -1;

                        if (WaterDepth0[a, b] > DepthShelf[a, b])
                        {
                            WaterDepth0[a, b] = DepthShelf[a, b];
                        }
                    }
                    m++;
                }
            }


            // Calculate Domain Depth from continental shelf depth
            for (s = ymax - 1; s >= 0; s--)
            {
                for (r = xDisplayStart; r < xDisplayEnd; r++)
                {
                    DomainDepthCS[r, s] = maxDomainDepth - DepthShelf[r, s];
                }
            }


            // Calculate amount of material in cells, BELOW 0m
            //StreamWriter DepthShelfMaterial_FILE = new StreamWriter("OUTPUT_FILES/DepthShelfMaterial_File.dat");
            //StreamWriter TElevationCS_FILE = new StreamWriter("OUTPUT_FILES/TElevationCS_File.dat");
            //StreamWriter Volume_FILE = new StreamWriter("OUTPUT_FILES/Volume_File.dat");
            //StreamWriter AboveWater_FILE = new StreamWriter("OUTPUT_FILES/AboveWater_File.dat");
            //DepthShelfMaterial_FILE.Write("ncols 150" + Environment.NewLine + "nrows 100" + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);
            //TElevationCS_FILE.Write("ncols 150" + Environment.NewLine + "nrows 100" + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);
            //Volume_FILE.Write("ncols 150" + Environment.NewLine + "nrows 100" + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);
            //AboveWater_FILE.Write("ncols 150" + Environment.NewLine + "nrows 100" + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);

            // Batch
            StreamWriter TElevationDomain_FILE;
            if (autorestart == 1)
            {
                TElevationDomain_FILE = new StreamWriter("OUTPUT_FILES/Run_" + Restart_count + "/TElevationDomain_File_" + Restart_count + "_" + counter + ".dat");
                wavesavename = "OUTPUT_FILES/Run_" + Restart_count + "/wavedata.out";
            }
            else
            {
                TElevationDomain_FILE = new StreamWriter("OUTPUT_FILES/TElevationDomain_File_" + counter + ".dat");
                wavesavename = "OUTPUT_FILES/wavedata.out";
            }

            TElevationDomain_FILE.Write("ncols 150" + Environment.NewLine + "nrows 100" + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);

            for (s = ymax - 1; s >= 0; s--)
            {
                for (r = xDisplayStart; r < xDisplayEnd; r++)
                {
                    DepthShelfMaterial[r, s] = DepthShelf[r, s] - WaterDepth0[r, s];                                        // ONLY FOR CELLS ABOVE THE WATER 
                    TElevationCS[r, s] = DepthShelfMaterial[r, s] + Elevation[r, s];
                    
                    TElevationDomain[r, s] = TElevationCS[r, s] + DomainDepthCS[r, s];
                    Volume[r, s] = TElevationCS[r, s] * CellWidth * CellWidth;

                    if (TElevationDomain[r,s] >= WaterLevel + maxDomainDepth + WDThreshold)
                    {
                        AboveWater[r, s] = 1;
                    }
                    else
                    {
                        AboveWater[r,s] = 0;
                    }

                    TElevationDomain_FILE.Write(TElevationDomain[r, s] + " ");
                }
                TElevationDomain_FILE.Write(Environment.NewLine);
            }

            TElevationDomain_FILE.Close();

            // Finish off creating the arrays with PBCopy
            PeriodicBoundaryCopy();

            for (int wy = ymax - 1; wy >= 0; wy--)
            {
                for (int ex = 0; ex < pbEnd; ex++)
                {
                    TotalSediment += Volume[ex, wy]; 
                }
            }

            this.InfoStatusPanel.Text = "Loaded: type = " + input_type_flag.ToString();
        }
        
   
        void save_data(int typeflag, double tempcycle)
        {
            int x,y,nn;
            string FILENAME = "OUTPUT_FILES/DEM.out";        

            // turns file name into days from mins.
            tempcycle=tempcycle/1440;

            if (typeflag == 3 && tempcycle == 0)
            {
                FILENAME = "DEM_2.out";
            }

            if(typeflag >= 1 && typeflag < 4)
            {               
                using (StreamWriter sw = new StreamWriter(FILENAME)) 
                {
                    sw.Write("ncols         " + xmax);
                    sw.Write("\n");
                    sw.Write("nrows         " + (ymax*3));
                    sw.Write("\n");

                    for (nn=2; nn<=5; nn++)
                    {
                        sw.Write(inputheader[nn]);
                        sw.Write("\n");
                    }

                    for(x = 0; x < xmax; x++)
                    {
                        for (y = 0; y < ymax; y++)
                        {
                            if (typeflag == 3)
                            {
                                sw.Write(PercentFullSand[x, y] + PercentFullRock[x, y]);
                                sw.Write(" ");
                            }
                        }
                        sw.Write("\n");
                    }                   
                }               
            }
        }


        // Save Functions
        void SaveImageFunct()
        {
            int RockCheck = 1;      // Need all three to be checked for JPEG - need to sort this later!
            int SandCheck = 1;      // 1 = checked, 0 = not checked
            int XYCheck = 1;        // This is so they can be changed back after

            updateGraphics_Click_1(updateGraphicsButton, EventArgs.Empty);

            // Save image
            // Batch
            if (autorestart == 1)
            {
                m_objDrawingSurface.MakeTransparent();
                m_objDrawingSurface.Save("OUTPUT_FILES/Run_" + Restart_count + "/Simulation/" + savefilename + "_" + imageCount + ".png", System.Drawing.Imaging.ImageFormat.Png);
            }
            else
            {
                m_objDrawingSurface.MakeTransparent();
                m_objDrawingSurface.Save("OUTPUT_FILES/Simulation/" + savefilename + "_" + imageCount + ".png", System.Drawing.Imaging.ImageFormat.Png);
            }
  
            // Output Arrays too... 
            
            int x, y;

            imageCount++;
        }
        
        void SaveLineToFile()
        {
            //// Saves data line of shoreline position rather than entire array     
            //// Main concern is to have only one data point at each alongshore location
            //// Save file name will add extension '.' and the TimeStepValue    

            //int y, x, xtop, i;
            //double xsave;
            //string fileName = Convert.ToString(counter / SaveSpacing);

            ////MessageBox.Show("Saving Line to File \n Saving as: " + "TEST_FILES/" + fileName + ".out");
            //StreamWriter saveLineFile = new StreamWriter("OUTPUT_FILES/Simulation/" + fileName + ".out");

            //for (y = 0; y < ymax; y++)
            //{
            //    x = xDisplayStart;
            //    xtop = xmax;

            //    // Step back to where we encounter allbeach
            //    while (AllBeach[x, y] == 0)
            //    {
            //        x -= 1;
            //    }

            //    // If on side of shape, need to average
            //    if (PercentFullSand[x + 2, y] > 0)
            //    {
            //        xtop = x + 1;
            //        while (PercentFullSand[xtop, y] > 0)
            //        {
            //            xtop += 1;
            //        }

            //        xsave = x;

            //        for (i = x + 1; i < xtop; i++)
            //        {
            //            xsave += PercentFullSand[i, y];
            //        }
            //    }

            //    // Otherwise Regular Beach Condition
            //    else
            //    {
            //        xsave = x + PercentFullSand[x + 1, y];
            //    }

            //    // note this assumes average of beach locations should be 0.5 percentfull
            //    saveLineFile.Write(xsave - InitBeach + 0.5);
            //}
            //saveLineFile.Close();
            ////MessageBox.Show("Line file saved!");
        }

        void SaveSandToFile()
        {
            ////Saves current AllBeach[][] and PercentFullSand[][] data arrays to file  
            ////Save file name will add extension '.' and the TimeStepValue         
            ////LMV - Save AllRock[][], PercentFullRock[][], TypeOfRock[][]             

            //int x, y;

            //StreamWriter saveSandFile = new StreamWriter("OUTPUT_FILES/Sand" + "Sand" + "_" + counter + ".out");

            //if (SaveFile == 1)
            //{
            //    for (y = 0; y < ymax; y++)
            //    {
            //        for (x = xDisplayStart; x < xDisplayEnd; x++)
            //        {
            //            saveSandFile.Write(TypeOfRock[x, y]);
            //        }
            //    }

            //    for (y = 0; y < ymax; y++)
            //    {
            //        for (x = xDisplayStart; x < xDisplayEnd; x++)
            //        {
            //            saveSandFile.Write(PercentFullRock[x, y]);
            //        }
            //    }

            //    for (y = 0; y < ymax; y++)
            //    {
            //        for (x = xDisplayStart; x < xDisplayEnd; x++)
            //        {
            //            saveSandFile.Write(PercentFullSand[x, y]);
            //        }
            //    }

            //    if (SaveAge == 1)
            //    {
            //        for (y = 0; y < ymax; y++)
            //        {
            //            for (x = xDisplayStart; x < xDisplayEnd; x++)
            //            {
            //                saveSandFile.Write(Age[x, y]);
            //            }
            //        }
            //    }
            //}

            ////Array output
            //if (SaveFile == 2)
            //{
            //    for (y = ymax - 1; y >= 0; y--)
            //    {
            //        for (x = xDisplayStart; x < xDisplayEnd; x++)
            //        {
            //            saveSandFile.Write(TypeOfRock[x, y]);
            //        }
            //        saveSandFile.Write(Environment.NewLine);
            //    }

            //    for (y = ymax - 1; y >= 0; y--)
            //    {
            //        for (x = xDisplayStart; x < xDisplayEnd; x++)
            //        {
            //            saveSandFile.Write(PercentFullRock[x, y]);
            //        }
            //        saveSandFile.Write(Environment.NewLine);
            //    }

            //    for (y = ymax - 1; y >= 0; y--)
            //    {
            //        for (x = xDisplayStart; x < xDisplayEnd; x++)
            //        {
            //            saveSandFile.Write(PercentFullSand[x, y]);
            //        }
            //        saveSandFile.Write(Environment.NewLine);
            //    }

            //    if (SaveAge == 1)
            //    {
            //        for (y = ymax - 1; y >= 0; y--)
            //        {
            //            for (x = xDisplayStart; x < xDisplayEnd; x++)
            //            {
            //                saveSandFile.Write(Age[x, y]);
            //            }
            //            saveSandFile.Write(Environment.NewLine);
            //        }
            //    }
            //}

            //saveSandFile.Close();
        }

        void SandOutput()
        {
            int x, y;
            double SandAmount = 0;
            string MovedSedVolPath = "OUTPUT_FILES/MovedSedVol.dat";
            StreamWriter TDomain = new StreamWriter("OUTPUT_FILES/TDomain.out");

            for (y = ymax - 1; y >= 0; y--)
            {
                for (x = 0; x < pbEnd; x++)
                {
                    //SandAmount += (Volume[x, y]);
                    TDomain.Write(TElevationDomain[x, y] + " ");
                }
                TDomain.Write(Environment.NewLine);
            }
            TDomain.Close();

            StreamWriter SandAmountFile = new StreamWriter(MovedSedVolPath);
            SandAmountFile.Write(counter + " " + SandAmount + Environment.NewLine);
            SandAmountFile.Close();
            
            SandAmount = 0;        
        }

        void WaveOutFile()
        {
            StreamWriter WaveFileOutput;          
            if(counter == 0)
            {
                WaveFileOutput = new StreamWriter(wavesavename);
                WaveFileOutput.WriteLine(WaveAngle + " " + Period + " " + OffShoreWvHt);
            }
            else 
            {
                WaveFileOutput = File.AppendText(wavesavename); 
                WaveFileOutput.WriteLine((-WaveAngle * radtodeg) + " " + Period + " " + OffShoreWvHt);
                //WaveFileOutput.WriteLine(WaveAngle + " " + Period + " " + OffShoreWvHt);

            }
            
            WaveFileOutput.Close();
        }

        void MetaFile()
        {
        // Input Wave Distribution

            StreamWriter metaFile = new StreamWriter("OUTPUT_FILES/metaFile.out");

            metaFile.WriteLine("OffShoreWvHt = " + OffShoreWvHt);
            metaFile.WriteLine("Period = " + Period);
            metaFile.WriteLine("Asym = " + Asym);
            metaFile.WriteLine("Highness = " + (1 - Highness));
            metaFile.WriteLine("TimeStepValue (counter) = " + counter);
            metaFile.WriteLine("Duration = " + Duration);
            metaFile.WriteLine("SlowWeatherCoeff = " + SlowWeatherCoeff);
            metaFile.WriteLine("FastWeatherCoeff = " + FastWeatherCoeff);
            metaFile.WriteLine("PercentFineFast = " + PercentFineFast);
            metaFile.WriteLine("PercentFineSlow = " + PercentFineSlow);
            metaFile.WriteLine("ErosionRatePerYear = " + ErosionRatePerYear);
            metaFile.WriteLine("coastrotation = " + coastrotation);
            metaFile.WriteLine("waveheightchange = " + waveheightchange);
            metaFile.WriteLine("waveperiodchange = " + waveperiodchange);

            metaFile.Close();

        }

        void ResultsData()
        {
            // 
            // CM - records data used for analysing evolution of the coastline
            // Each piece of data has it's own file with timestamp
            //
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

            // Water
            StreamWriter Water;

            if (counter == 0)
            {
                Water = new StreamWriter(filelocation_results + "Water.out");

                Water.WriteLine(counter + " " + Asym + " " + Highness + " Counter asym highness");
                Water.WriteLine(counter + " " + WaterLevel + " " + HighWaterHeight + " Counter Tideslow Tidehigh");
                Water.WriteLine(counter + " " + SLR + " " + SLRrate + " Counter SLR SLRrate");
                Water.WriteLine(counter + " " + maxDomainDepth + " " + WDThreshold + " Counter MaxDomaiDepth WDThreshold");
                Water.Write(Environment.NewLine);
                Water.WriteLine("Counter WaterLevel");
                Water.WriteLine(counter + " " + WaterLevel);
                Water.Close();
            }
            else
            {
                Water = File.AppendText(filelocation_results + "Water.out");
                Water.WriteLine(counter + " " + WaterLevel + " " + Asym + " " + Highness);
                Water.Close();
            }
            

            // Sinuosity
            StreamWriter Sinuosity;
            double sinuosity = (double)TotalBeachCells / pbEnd;

            if (counter == 0)
            {
                Sinuosity = new StreamWriter(filelocation_results + "Sinuosity.out");
                Sinuosity.WriteLine("Counter Sinuosity");
                Sinuosity.WriteLine(counter + " " + sinuosity);
                Sinuosity.Close();
            }
            else
            {
                Sinuosity = File.AppendText(filelocation_results + "Sinuosity.out");
                Sinuosity.WriteLine(counter + " " + sinuosity);
                Sinuosity.Close();
            }
            


            // Volume Wet-Dry
            StreamWriter above_water = new StreamWriter(filelocation_results + "above_water.out");
            StreamWriter Volume_File = new StreamWriter(filelocation_results + "Volume.out");

            int y_it = 0;
            int x_it = 0;

            for (y_it = 0; y_it < ymax; y_it++)
            {
                for (x_it = 0; x_it < pbEnd; x_it++)
                {
                    if (AboveWater[x_it, y_it] == 1)
                    {
                        Vol_Dry += Volume[x_it, y_it];
                        Cells_Dry++;
                    }
                    else if (AboveWater[x_it, y_it] == 0)
                    {
                        Vol_Wet += Volume[x_it, y_it];
                        Cells_Wet++;
                    }
                    else
                    {

                    }
                    
                    above_water.Write(AboveWater[x_it, y_it] + " ");
                    Volume_File.Write(Volume[x_it, y_it] + " ");
                }
                above_water.Write(Environment.NewLine);
                Volume_File.Write(Environment.NewLine);
            }
            above_water.Close();
            Volume_File.Close();


            StreamWriter Vol_WetDry;
            if (counter == 0)
            {
                StreamWriter cs_elev = new StreamWriter(filelocation_results + "cs_elev.out");
                for (int cs_Y = ymax - 1; cs_Y >= 0; cs_Y--)
                {
                    for (int cs_X = 0; cs_X < pbEnd; cs_X++)
                    {
                        cs_elev.Write(Volume[cs_X, cs_Y] + " ");
                    }
                    cs_elev.Write(Environment.NewLine);
                }
                cs_elev.Close();

                double starting_pert_cells = 96;                       // Taking from DEM, need to change if change DEM!!
                double starting_pert_vol = 149580000;                 // Taking from DEM, need to change if change DEM!!

                Start_Vol_Wet = Vol_Wet + starting_pert_vol;
                Start_Cells_Wet = Cells_Wet + starting_pert_cells;
                Start_Vol_Dry = Vol_Dry - starting_pert_vol;
                Start_Cells_Dry = Cells_Dry - starting_pert_cells;


                Vol_WetDry = new StreamWriter(filelocation_results + "Vol_WetDry.out");
                Vol_WetDry.WriteLine("Counter StartCount_Pert StartVol_Pert");
                Vol_WetDry.WriteLine(counter + " " + starting_pert_cells + " " + starting_pert_vol);
                Vol_WetDry.WriteLine(Environment.NewLine);
                Vol_WetDry.WriteLine("Counter CellsWet VolWet CellsDry VolDry");
                Vol_WetDry.WriteLine(counter + " " + Cells_Wet + " " + Vol_Wet + " " + Cells_Dry + " " + Vol_Dry);
                Vol_WetDry.Close();
            }
            else
            {
                Vol_WetDry = File.AppendText(filelocation_results + "Vol_WetDry.out");
                Vol_WetDry.WriteLine(counter + " " + Cells_Wet + " " + Vol_Wet + " " + Cells_Dry + " " + Vol_Dry);
                Vol_WetDry.Close();
            }
            

            // Shoreface Slope (Linear Regression)
            int xx = 0;
            double[] SF_Slope = new double[4];
            double SF_Average = 0;
            for (int repeat = 0; repeat < 4; repeat++)
            {
                double SumX = 0;
                double SumY = 0;
                double SumXY = 0;
                double SumX2 = 0;
                double SumY2 = 0;
                int xcount = 0;

                int yy = ymax - 2;
                xx += pbEnd / 5;

                while (AboveWater[xx, yy] == 0)
                {
                    xcount++;
                    SumX += CellWidth * xcount;
                    SumY += TElevationDomain[xx, yy];
                    SumXY += (CellWidth * xcount) * (TElevationDomain[xx, yy]);
                    SumX2 += (CellWidth * xcount) * (CellWidth * xcount);
                    SumY2 += (TElevationDomain[xx, yy] * TElevationDomain[xx, yy]);

                    yy--;
                }
                SF_Slope[repeat] = (((xcount * SumXY) - (SumX * SumY)) / ((xcount * SumX2) - (SumX * SumX)));
            }

            for (int i = 0; i < 4; i++)
            {
                SF_Average += SF_Slope[i];
            }

            SF_Average /= 4;

            StreamWriter SFS;
            if (counter == 0)
            {
                SFS = new StreamWriter(filelocation_results + "SF_Slope.out");
                SFS.WriteLine("Counter ShorefaceSlope");
                SFS.WriteLine(counter + " " + SF_Average);
                SFS.Close();
            }
            else
            {
                SFS = File.AppendText(filelocation_results + "SF_Slope.out");
                SFS.WriteLine(counter + " " + SF_Average);
                SFS.Close();
            }


            // Local Beach Slope
            int xxx = 0;
            double[] B_Slope = new double[4];
            double B_Average = 0;
            for (int repeat = 0; repeat < 4; repeat++)
            {
                double SumX = 0;
                double SumY = 0;
                double SumXY = 0;
                double SumX2 = 0;
                double SumY2 = 0;
                int xcount = 0;

                int yy = 3;
                xxx += pbEnd / 5;

                while (AboveWater[xxx, yy] == 1)
                {
                    xcount++;
                    SumX += CellWidth * xcount;
                    SumY += TElevationDomain[xxx, yy];
                    SumXY += (CellWidth * xcount) * (TElevationDomain[xxx, yy]);
                    SumX2 += (CellWidth * xcount) * (CellWidth * xcount);
                    SumY2 += (TElevationDomain[xxx, yy] * TElevationDomain[xxx, yy]);

                    yy++;
                }
                B_Slope[repeat] = (((xcount * SumXY) - (SumX * SumY)) / ((xcount * SumX2) - (SumX * SumX)));
            }

            for (int i = 0; i < 4; i++)
            {
                B_Average += B_Slope[i];
            }

            B_Average = (B_Average / 4) * -1;

            StreamWriter B_slope;
            if (counter == 0)
            {
                B_slope = new StreamWriter(filelocation_results + "B_Slope.out");
                B_slope.WriteLine("Counter BeachSlope");
                B_slope.WriteLine(counter + " " + B_Average);
                B_slope.Close();
            }
            else
            {
                B_slope = File.AppendText(filelocation_results + "B_Slope.out");
                B_slope.WriteLine(counter + " " + B_Average);
                B_slope.Close();
            }
           



            // Net Erosion/Accretion
            StreamWriter XY_array;
            if (counter == 0)
            {
                XY_array = new StreamWriter(filelocation_results + "XY_array.out");
                XY_array.WriteLine("Counter i X Y");

                for (int i = 0; i < TotalBeachCells; i++)
                {
                    XY_array.WriteLine(counter + " " + i + " " + X[i] + " " + Y[i]);
                }
                XY_array.WriteLine(Environment.NewLine);
                XY_array.Close();
            }
            else
            {
                XY_array = File.AppendText(filelocation_results + "XY_array.out");

                for (int i = 0; i < TotalBeachCells; i++)
                {
                    XY_array.WriteLine(counter + " " + i + " " + X[i] + " " + Y[i]);
                }
                XY_array.WriteLine(Environment.NewLine);

                XY_array.Close();
            }

            


            // Lifecycle of features
            int flag_lifecycle = 0;
            int flag_prevpeak = 0;
            int flag_its = 0;
            int Peak_count = 0;
            double CrossShore = 0;              // How far into the sea do the features project?
            double LongShore = 0;               // How far/rate of longshore movement


            for (int Yy = ymax - 3; Yy > 2; Yy--)
            {
                for (int Xx = 4; Xx < pbEnd - 2; Xx++)
                {
                    if (AboveWater[Xx, Yy] == 1 && flag_lifecycle == 0)
                    {
                        CrossShore = Yy;
                        LongShore = Xx;

                        flag_lifecycle = 1;
                        flag_its++;
                        Peak_count = 1;
                    }
                    else if (AboveWater[Xx, Yy] == 1 && flag_lifecycle == 1 && AboveWater[Xx - 1, Yy] == 0 && AboveWater[Xx - 2, Yy] == 0 && AboveWater[Xx - 3, Yy] == 0)
                    {
                        Peak_count += 1;
                    }
                }
                if (flag_lifecycle == 1)
                {
                    if (flag_its == 1 && Peak_count < 3 || Peak_count > flag_prevpeak)
                    {
                        // Look at the next row down
                        // Likely to have caught only one of the peaks, just check!
                        flag_prevpeak = Peak_count;
                        Peak_count = 0;
                    }
                    else if (Peak_count < flag_prevpeak)
                    {
                        Peak_count = flag_prevpeak;
                        break;
                    }
                    else
                    {
                        break;
                    }
                }
            }

            StreamWriter Lifecycle;
            if (counter == 0)
            {
                Lifecycle = new StreamWriter(filelocation_results + "Lifecycle.out");
                Lifecycle.WriteLine("Counter CrossShore Longshore Peak_count");
                Lifecycle.WriteLine(counter + " " + CrossShore + " " + LongShore + " " + Peak_count);
                Lifecycle.Close();
            }
            else
            {
                Lifecycle = File.AppendText(filelocation_results + "Lifecycle.out");
                Lifecycle.WriteLine(counter + " " + CrossShore + " " + LongShore + " " + Peak_count);
                Lifecycle.Close();
            }
            


            // Average size of landforms
            double Landform_size = 0;                               // Area (number of cells!)
            double Lanform_volume = 0;                              // Volume

            Landform_size = (Start_Cells_Wet - Cells_Wet) / Peak_count;
            Lanform_volume = (Start_Vol_Wet - Vol_Wet) / Peak_count;

            StreamWriter LandformSize;
            if (counter == 0)
            {
                LandformSize = new StreamWriter(filelocation_results + "LandformSize.out");
                LandformSize.WriteLine("Counter LandformSize LandformVol PeakCount");
                LandformSize.WriteLine(counter + " " + Landform_size + " " + Lanform_volume + " " + Peak_count);
                LandformSize.Close();
            }
            else
            {
                LandformSize = File.AppendText(filelocation_results + "LandformSize.out");
                LandformSize.WriteLine(counter + " " + Landform_size + " " + Lanform_volume + " " + Peak_count);
                LandformSize.Close();
            }


            // Above Average Shoreline position
                // Calculate average position of the shoreline, anything above water, seaward of this line is considered a perturbation
            int averageY = 0;
            double Feature_vol = 0;
            double Feature_cells = 0;

            for (int ii = 0; ii < TotalBeachCells; ii++)
            {
                averageY += Y[ii];
            }
            if (TotalBeachCells > 0)
            {
                averageY = (averageY / TotalBeachCells) + 1;
            }
            
            for (int y_start = averageY; y_start < ymax; y_start++)
            {
                for (int x_start = 0; x_start < pbEnd; x_start++)
                {
                    if (AboveWater[x_start, y_start] == 1)
                    {
                        Feature_vol += Volume[x_start, y_start];
                        Feature_cells++;
                    }
                }
            }


            StreamWriter LandformSize_avgShoreline;
            if (counter == 0)
            {
                LandformSize_avgShoreline = new StreamWriter(filelocation_results + "LandformSize_avgShrln.out");
                LandformSize_avgShoreline.WriteLine("Counter AverageY TotalLandformSize TotalLandformVol PeakCount Landformsize Landformvol");
                LandformSize_avgShoreline.WriteLine(counter + " " + averageY + " " + Feature_cells + " " + Feature_vol + " " + Peak_count + " " + (Feature_vol/Peak_count) + " " + (Feature_cells/Peak_count));
                LandformSize_avgShoreline.Close();
            }
            else
            {
                LandformSize_avgShoreline = File.AppendText(filelocation_results + "LandformSize_avgShrln.out");
                LandformSize_avgShoreline.WriteLine(counter + " " + averageY + " " + Feature_cells + " " + Feature_vol + " " + Peak_count + " " + (Feature_vol / Peak_count) + " " + (Feature_cells / Peak_count));
                LandformSize_avgShoreline.Close();
            }
        }


    }
}

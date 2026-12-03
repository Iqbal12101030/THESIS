 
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
    /// <summary>
    /// Summary description for Form1.
    /// </summary>
    public partial class Form1 : System.Windows.Forms.Form
    {
    
        // The main entry point for the application.


        [STAThread]


        // Start the progrm
        static void Main() 
        {
            if (autorestart == 1)
            {
                string dir_name = Environment.CurrentDirectory;
                string[] split = dir_name.Split(new[] { "_Split" }, StringSplitOptions.None);
                //string[] split_2 = split[1].Split(new[] { '\\' }, StringSplitOptions.None);

                Restart_count = Convert.ToInt32(split[1]);

                //string Restart_Count_FILE = "INPUT_FILES/Restart_Count_FILE.txt";
                
                //StreamReader reader = new StreamReader(Restart_Count_FILE);
                //Restart_count = Convert.ToInt32(reader.ReadToEnd());
                //reader.Close();

                //StreamWriter writer = new StreamWriter(Restart_Count_FILE);
                //writer.Write(Restart_count + 1);
                //writer.Close();

                Directory.CreateDirectory("OUTPUT_FILES/Run_" + Restart_count);
                Directory.CreateDirectory("OUTPUT_FILES/Run_" + Restart_count + "/Simulation");
            }
            
            Application.Run(new Form1());
        }
        public Form1()
        {
            InitializeComponent();
        }
        private void Form1_Load(object sender, System.EventArgs e)
        {
            zoomPanImageBox1.Height = this.Height - 225;
            zoomPanImageBox1.Width = this.Width - 20;

            HttpWebRequest req;
            HttpWebResponse res;

            try
            {
                req = (HttpWebRequest)WebRequest.Create("http://www.coulthard.org.uk/");
                res = (HttpWebResponse)req.GetResponse();
            }
            catch
            {
                /// do nothing.
            }

            this.Text = basetext;
        }
        protected override void Dispose(bool disposing)
        {
            if (disposing)
            {
                if (components != null)
                {
                    components.Dispose();
                }
            }
            base.Dispose(disposing);
        }

        // Form Show/Close
        private void Form1_Shown(object sender, EventArgs e)
        {
            // Batch
            if (autorestart == 1)
            {
                if (Restart_count > 1)
                {
                    loadDataButton.PerformClick();
                }
            }
        }
        private void Form1_FormClosing(object sender, FormClosingEventArgs e)
        {
            // Batch
            if (autorestart == 1)
            {
                e.Cancel = false;
            }
            else
            {
                pauseButton_Click(pauseButton, EventArgs.Empty);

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

                    e.Cancel = false;
                }
                else
                {
                    resumeButton_Click(resumeButton, EventArgs.Empty);
                }
            }
        }


        // Set-up the GUI
        private void InitializeComponent()
        {
            this.components = new System.ComponentModel.Container();
            this.loadDataButton = new System.Windows.Forms.Button();
            this.mainMenu1 = new System.Windows.Forms.MainMenu(this.components);
            this.menuItemFile = new System.Windows.Forms.MenuItem();
            this.menuItemFileOpen = new System.Windows.Forms.MenuItem();
            this.menuItemFileSaveAs = new System.Windows.Forms.MenuItem();
            this.menuItemFileSave = new System.Windows.Forms.MenuItem();
            this.menuItemGraphics = new System.Windows.Forms.MenuItem();
            this.menuItemGraphicsRock = new System.Windows.Forms.MenuItem();
            this.menuItemGraphicsSand = new System.Windows.Forms.MenuItem();
            this.menuItemGraphicsXY = new System.Windows.Forms.MenuItem();
            this.menuItemGraphicInitialXY = new System.Windows.Forms.MenuItem();
            this.menuItemGraphicDepth = new System.Windows.Forms.MenuItem();
            this.menuItemGraphicVolume = new System.Windows.Forms.MenuItem();
            this.menuItemShadow = new System.Windows.Forms.MenuItem();
            this.statusBar1 = new System.Windows.Forms.StatusBar();
            this.InfoStatusPanel = new System.Windows.Forms.StatusBarPanel();
            this.IterationStatusPanel = new System.Windows.Forms.StatusBarPanel();
            this.TimeStatusPanel = new System.Windows.Forms.StatusBarPanel();
            this.QwStatusPanel = new System.Windows.Forms.StatusBarPanel();
            this.QsStatusPanel = new System.Windows.Forms.StatusBarPanel();
            this.waveAnglePanel = new System.Windows.Forms.StatusBarPanel();
            this.startButton = new System.Windows.Forms.Button();
            this.quitSaveButton = new System.Windows.Forms.Button();
            this.updateGraphicsButton = new System.Windows.Forms.Button();
            this.UpdateGraphPanel = new System.Windows.Forms.Panel();
            this.SandOutputButton = new System.Windows.Forms.Button();
            this.ViewTabsCheck = new System.Windows.Forms.CheckBox();
            this.trackBar1 = new System.Windows.Forms.TrackBar();
            this.Graphic_ContrastSlider = new System.Windows.Forms.GroupBox();
            this.ContrastLab = new System.Windows.Forms.Label();
            this.ZoomSlider = new System.Windows.Forms.GroupBox();
            this.ZoomLab = new System.Windows.Forms.Label();
            this.trackBar2 = new System.Windows.Forms.TrackBar();
            this.pauseButton = new System.Windows.Forms.Button();
            this.resumeButton = new System.Windows.Forms.Button();
            this.openFileDialog1 = new System.Windows.Forms.OpenFileDialog();
            this.DescriptionTab = new System.Windows.Forms.TabPage();
            this.DescripTB = new System.Windows.Forms.TextBox();
            this.WaveTab = new System.Windows.Forms.TabPage();
            this.AsymTB = new System.Windows.Forms.TextBox();
            this.HighTB = new System.Windows.Forms.TextBox();
            this.AsymLab = new System.Windows.Forms.Label();
            this.HighLab = new System.Windows.Forms.Label();
            this.label2 = new System.Windows.Forms.Label();
            this.UALab = new System.Windows.Forms.Label();
            this.UA_WaveTick = new System.Windows.Forms.CheckBox();
            this.label1 = new System.Windows.Forms.Label();
            this.WaveBrowseButton = new System.Windows.Forms.Button();
            this.WaveFileTB = new System.Windows.Forms.TextBox();
            this.WPLoadTB = new System.Windows.Forms.TextBox();
            this.WALoadTB = new System.Windows.Forms.TextBox();
            this.WHLoadTB = new System.Windows.Forms.TextBox();
            this.WPeriodTB = new System.Windows.Forms.TextBox();
            this.WAngleTB = new System.Windows.Forms.TextBox();
            this.WHeightTB = new System.Windows.Forms.TextBox();
            this.WPLoadLab = new System.Windows.Forms.Label();
            this.WALoadLab = new System.Windows.Forms.Label();
            this.WHLoadLab = new System.Windows.Forms.Label();
            this.ManWavLabel = new System.Windows.Forms.Label();
            this.ManWavTick = new System.Windows.Forms.CheckBox();
            this.WavSourceTitle = new System.Windows.Forms.Label();
            this.ManWavTitle = new System.Windows.Forms.Label();
            this.LoadWaveTitle = new System.Windows.Forms.Label();
            this.BinnedLabel = new System.Windows.Forms.Label();
            this.BinnedTick = new System.Windows.Forms.CheckBox();
            this.WaveTickLabel = new System.Windows.Forms.Label();
            this.WaveFileTick = new System.Windows.Forms.CheckBox();
            this.WPeriodLabel = new System.Windows.Forms.Label();
            this.WAngleLabel = new System.Windows.Forms.Label();
            this.WHeightLabel = new System.Windows.Forms.Label();
            this.WaveFileLabel = new System.Windows.Forms.Label();
            this.shapeContainer2 = new Microsoft.VisualBasic.PowerPacks.ShapeContainer();
            this.lineShape3 = new Microsoft.VisualBasic.PowerPacks.LineShape();
            this.lineShape2 = new Microsoft.VisualBasic.PowerPacks.LineShape();
            this.DEMTab = new System.Windows.Forms.TabPage();
            this.label3 = new System.Windows.Forms.Label();
            this.InitPertLab = new System.Windows.Forms.Label();
            this.InitPertTick = new System.Windows.Forms.CheckBox();
            this.PertLab = new System.Windows.Forms.Label();
            this.PertTick = new System.Windows.Forms.CheckBox();
            this.orText = new System.Windows.Forms.Label();
            this.DEMDimTitle = new System.Windows.Forms.Label();
            this.DEMSourceTitle = new System.Windows.Forms.Label();
            this.RowsTB = new System.Windows.Forms.TextBox();
            this.RowLabel = new System.Windows.Forms.Label();
            this.ColLabel = new System.Windows.Forms.Label();
            this.ColumnTB = new System.Windows.Forms.TextBox();
            this.BlockLabel = new System.Windows.Forms.Label();
            this.BlockTick = new System.Windows.Forms.CheckBox();
            this.WigglyLabel = new System.Windows.Forms.Label();
            this.WigglyTick = new System.Windows.Forms.CheckBox();
            this.NormLabel = new System.Windows.Forms.Label();
            this.NormTick = new System.Windows.Forms.CheckBox();
            this.CompDEMLabel = new System.Windows.Forms.Label();
            this.CompDEMTick = new System.Windows.Forms.CheckBox();
            this.DEMLabel = new System.Windows.Forms.Label();
            this.DEMTick = new System.Windows.Forms.CheckBox();
            this.DEMBrowseButton = new System.Windows.Forms.Button();
            this.DEMTextBox = new System.Windows.Forms.TextBox();
            this.shapeContainer1 = new Microsoft.VisualBasic.PowerPacks.ShapeContainer();
            this.lineShape1 = new Microsoft.VisualBasic.PowerPacks.LineShape();
            this.MainWindowTabs = new System.Windows.Forms.TabControl();
            this.TideTab = new System.Windows.Forms.TabPage();
            this.StepSLR_Lab = new System.Windows.Forms.Label();
            this.StepSLR_Tick = new System.Windows.Forms.CheckBox();
            this.DoSLRLab = new System.Windows.Forms.Label();
            this.DoSLRTick = new System.Windows.Forms.CheckBox();
            this.RateSLR_TB = new System.Windows.Forms.TextBox();
            this.RateSLRLab = new System.Windows.Forms.Label();
            this.SLR_TB = new System.Windows.Forms.TextBox();
            this.SLRLab = new System.Windows.Forms.Label();
            this.SLRTitle = new System.Windows.Forms.Label();
            this.TidesTitle = new System.Windows.Forms.Label();
            this.DoTidesLabel = new System.Windows.Forms.Label();
            this.DoTidesTick = new System.Windows.Forms.CheckBox();
            this.HighTideTB = new System.Windows.Forms.TextBox();
            this.HighTideLab = new System.Windows.Forms.Label();
            this.LowTideTB = new System.Windows.Forms.TextBox();
            this.LowTideLab = new System.Windows.Forms.Label();
            this.shapeContainer5 = new Microsoft.VisualBasic.PowerPacks.ShapeContainer();
            this.lineShape6 = new Microsoft.VisualBasic.PowerPacks.LineShape();
            this.ErosionTab = new System.Windows.Forms.TabPage();
            this.WeatheringTitle = new System.Windows.Forms.Label();
            this.ErosionTitle = new System.Windows.Forms.Label();
            this.RockWeatherTB = new System.Windows.Forms.TextBox();
            this.PercentSlowTB = new System.Windows.Forms.TextBox();
            this.PercentSlowLab = new System.Windows.Forms.Label();
            this.PercentFastTB = new System.Windows.Forms.TextBox();
            this.PercentFastLab = new System.Windows.Forms.Label();
            this.FastWeatherTB = new System.Windows.Forms.TextBox();
            this.FastWeatherLab = new System.Windows.Forms.Label();
            this.SlowWeatherTB = new System.Windows.Forms.TextBox();
            this.SlowWeatherLab = new System.Windows.Forms.Label();
            this.ErosRateTB = new System.Windows.Forms.TextBox();
            this.ErosRateLab = new System.Windows.Forms.Label();
            this.shapeContainer3 = new Microsoft.VisualBasic.PowerPacks.ShapeContainer();
            this.lineShape4 = new Microsoft.VisualBasic.PowerPacks.LineShape();
            this.RockWeatherLab = new System.Windows.Forms.Label();
            this.SourceSinkTab = new System.Windows.Forms.TabPage();
            this.SinkinessTB = new System.Windows.Forms.TextBox();
            this.SinkinessLab = new System.Windows.Forms.Label();
            this.YSourceTB = new System.Windows.Forms.TextBox();
            this.YSourceLab = new System.Windows.Forms.Label();
            this.XSourceTB = new System.Windows.Forms.TextBox();
            this.XSourceLab = new System.Windows.Forms.Label();
            this.ColSourceTick = new System.Windows.Forms.CheckBox();
            this.ColSourceLab = new System.Windows.Forms.Label();
            this.YSinkTB = new System.Windows.Forms.TextBox();
            this.YSinkLab = new System.Windows.Forms.Label();
            this.XSinkTB = new System.Windows.Forms.TextBox();
            this.XSinkLab = new System.Windows.Forms.Label();
            this.ColSinkTick = new System.Windows.Forms.CheckBox();
            this.ColSinkLab = new System.Windows.Forms.Label();
            this.SinkTick = new System.Windows.Forms.CheckBox();
            this.SinkTickLab = new System.Windows.Forms.Label();
            this.SourceTick = new System.Windows.Forms.CheckBox();
            this.SourceTickLab = new System.Windows.Forms.Label();
            this.NumSinkTB = new System.Windows.Forms.TextBox();
            this.NumSinkLab = new System.Windows.Forms.Label();
            this.SinksTab = new System.Windows.Forms.Label();
            this.SourcesTab = new System.Windows.Forms.Label();
            this.NumSourceTB = new System.Windows.Forms.TextBox();
            this.NumSourceLab = new System.Windows.Forms.Label();
            this.shapeContainer4 = new Microsoft.VisualBasic.PowerPacks.ShapeContainer();
            this.lineShape5 = new Microsoft.VisualBasic.PowerPacks.LineShape();
            this.Outputs = new System.Windows.Forms.TabPage();
            this.RunLengthTB = new System.Windows.Forms.TextBox();
            this.RunLengthLab = new System.Windows.Forms.Label();
            this.OutputNameTB = new System.Windows.Forms.TextBox();
            this.OutputNameLab = new System.Windows.Forms.Label();
            this.SaveFreqTB = new System.Windows.Forms.TextBox();
            this.SaveFreqLab = new System.Windows.Forms.Label();
            this.CoordTT = new System.Windows.Forms.ToolTip(this.components);
            this.SeeTabsButton = new System.Windows.Forms.Button();
            this.zoomPanImageBox1 = new Smallwisdom.Windows.Forms.ZoomPanImageBox();
            ((System.ComponentModel.ISupportInitialize)(this.InfoStatusPanel)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.IterationStatusPanel)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.TimeStatusPanel)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.QwStatusPanel)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.QsStatusPanel)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.waveAnglePanel)).BeginInit();
            this.UpdateGraphPanel.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.trackBar1)).BeginInit();
            this.Graphic_ContrastSlider.SuspendLayout();
            this.ZoomSlider.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.trackBar2)).BeginInit();
            this.DescriptionTab.SuspendLayout();
            this.WaveTab.SuspendLayout();
            this.DEMTab.SuspendLayout();
            this.MainWindowTabs.SuspendLayout();
            this.TideTab.SuspendLayout();
            this.ErosionTab.SuspendLayout();
            this.SourceSinkTab.SuspendLayout();
            this.Outputs.SuspendLayout();
            this.SuspendLayout();
            // 
            // loadDataButton
            // 
            this.loadDataButton.Anchor = ((System.Windows.Forms.AnchorStyles)((System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left)));
            this.loadDataButton.Location = new System.Drawing.Point(6, 291);
            this.loadDataButton.Name = "loadDataButton";
            this.loadDataButton.Size = new System.Drawing.Size(100, 24);
            this.loadDataButton.TabIndex = 7;
            this.loadDataButton.Text = "Load Data";
            this.loadDataButton.Click += new System.EventHandler(this.loadDataButton_Click);
            // 
            // mainMenu1
            // 
            this.mainMenu1.MenuItems.AddRange(new System.Windows.Forms.MenuItem[] {
            this.menuItemFile,
            this.menuItemGraphics});
            // 
            // menuItemFile
            // 
            this.menuItemFile.Index = 0;
            this.menuItemFile.MenuItems.AddRange(new System.Windows.Forms.MenuItem[] {
            this.menuItemFileOpen,
            this.menuItemFileSaveAs,
            this.menuItemFileSave});
            this.menuItemFile.Text = "FILE";
            // 
            // menuItemFileOpen
            // 
            this.menuItemFileOpen.Index = 0;
            this.menuItemFileOpen.Text = "Open";
            this.menuItemFileOpen.Click += new System.EventHandler(this.menuItemFileOpen_Click);
            // 
            // menuItemFileSaveAs
            // 
            this.menuItemFileSaveAs.Index = 1;
            this.menuItemFileSaveAs.Text = "Save As";
            this.menuItemFileSaveAs.Click += new System.EventHandler(this.menuItemFileSave_Click);
            // 
            // menuItemFileSave
            // 
            this.menuItemFileSave.Index = 2;
            this.menuItemFileSave.Text = "Save";
            this.menuItemFileSave.Click += new System.EventHandler(this.menuItemFileSave_Click);
            // 
            // menuItemGraphics
            // 
            this.menuItemGraphics.Index = 1;
            this.menuItemGraphics.MenuItems.AddRange(new System.Windows.Forms.MenuItem[] {
            this.menuItemGraphicsRock,
            this.menuItemGraphicsSand,
            this.menuItemGraphicsXY,
            this.menuItemGraphicInitialXY,
            this.menuItemGraphicDepth,
            this.menuItemGraphicVolume,
            this.menuItemShadow});
            this.menuItemGraphics.Text = "GRAPHICS";
            // 
            // menuItemGraphicsRock
            // 
            this.menuItemGraphicsRock.Index = 0;
            this.menuItemGraphicsRock.Text = "Ero / Depo";
            this.menuItemGraphicsRock.Click += new System.EventHandler(this.menuItemGraphicsRock_Click);
            // 
            // menuItemGraphicsSand
            // 
            this.menuItemGraphicsSand.Checked = true;
            this.menuItemGraphicsSand.Index = 1;
            this.menuItemGraphicsSand.Text = "Sand";
            this.menuItemGraphicsSand.Click += new System.EventHandler(this.menuItemGraphicsSand_Click);
            // 
            // menuItemGraphicsXY
            // 
            this.menuItemGraphicsXY.Checked = true;
            this.menuItemGraphicsXY.Index = 2;
            this.menuItemGraphicsXY.Text = "XY Coastline";
            this.menuItemGraphicsXY.Click += new System.EventHandler(this.menuItemGraphicsXY_Click);
            // 
            // menuItemGraphicInitialXY
            // 
            this.menuItemGraphicInitialXY.Index = 3;
            this.menuItemGraphicInitialXY.Text = "Initial XY";
            this.menuItemGraphicInitialXY.Click += new System.EventHandler(this.menuItemGraphicInitialXY_Click);
            // 
            // menuItemGraphicDepth
            // 
            this.menuItemGraphicDepth.Enabled = false;
            this.menuItemGraphicDepth.Index = 4;
            this.menuItemGraphicDepth.Text = "Depth";
            this.menuItemGraphicDepth.Click += new System.EventHandler(this.menuItemGraphicDepth_Click);
            // 
            // menuItemGraphicVolume
            // 
            this.menuItemGraphicVolume.Checked = true;
            this.menuItemGraphicVolume.Index = 5;
            this.menuItemGraphicVolume.Text = "Volume";
            this.menuItemGraphicVolume.Click += new System.EventHandler(this.menuItemGraphicVolume_Click);
            // 
            // menuItemShadow
            // 
            this.menuItemShadow.Index = 6;
            this.menuItemShadow.Text = "Shadow";
            this.menuItemShadow.Click += new System.EventHandler(this.menuItemShadow_Click);
            // 
            // statusBar1
            // 
            this.statusBar1.Location = new System.Drawing.Point(0, 343);
            this.statusBar1.Name = "statusBar1";
            this.statusBar1.Panels.AddRange(new System.Windows.Forms.StatusBarPanel[] {
            this.InfoStatusPanel,
            this.IterationStatusPanel,
            this.TimeStatusPanel,
            this.QwStatusPanel,
            this.QsStatusPanel,
            this.waveAnglePanel});
            this.statusBar1.ShowPanels = true;
            this.statusBar1.Size = new System.Drawing.Size(1088, 19);
            this.statusBar1.SizingGrip = false;
            this.statusBar1.TabIndex = 144;
            this.statusBar1.Text = "statusBar1";
            this.statusBar1.PanelClick += new System.Windows.Forms.StatusBarPanelClickEventHandler(this.statusBar1_PanelClick);
            // 
            // InfoStatusPanel
            // 
            this.InfoStatusPanel.Name = "InfoStatusPanel";
            this.InfoStatusPanel.Text = "info";
            this.InfoStatusPanel.Width = 200;
            // 
            // IterationStatusPanel
            // 
            this.IterationStatusPanel.Name = "IterationStatusPanel";
            this.IterationStatusPanel.Text = "iterations";
            this.IterationStatusPanel.Width = 120;
            // 
            // TimeStatusPanel
            // 
            this.TimeStatusPanel.Name = "TimeStatusPanel";
            this.TimeStatusPanel.Text = "time";
            this.TimeStatusPanel.Width = 120;
            // 
            // QwStatusPanel
            // 
            this.QwStatusPanel.Name = "QwStatusPanel";
            this.QwStatusPanel.Text = "Qw";
            this.QwStatusPanel.Width = 120;
            // 
            // QsStatusPanel
            // 
            this.QsStatusPanel.Name = "QsStatusPanel";
            this.QsStatusPanel.Text = "Qs";
            this.QsStatusPanel.Width = 120;
            // 
            // waveAnglePanel
            // 
            this.waveAnglePanel.Name = "waveAnglePanel";
            this.waveAnglePanel.Text = "Wave Angle";
            // 
            // startButton
            // 
            this.startButton.Anchor = ((System.Windows.Forms.AnchorStyles)((System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left)));
            this.startButton.Location = new System.Drawing.Point(112, 291);
            this.startButton.Name = "startButton";
            this.startButton.Size = new System.Drawing.Size(88, 24);
            this.startButton.TabIndex = 146;
            this.startButton.Text = "Start!";
            this.startButton.Visible = false;
            this.startButton.Click += new System.EventHandler(this.main_loop);
            // 
            // quitSaveButton
            // 
            this.quitSaveButton.Anchor = ((System.Windows.Forms.AnchorStyles)((System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left)));
            this.quitSaveButton.Location = new System.Drawing.Point(341, 291);
            this.quitSaveButton.Name = "quitSaveButton";
            this.quitSaveButton.Size = new System.Drawing.Size(100, 24);
            this.quitSaveButton.TabIndex = 147;
            this.quitSaveButton.Text = "Quit and Save";
            this.quitSaveButton.Visible = false;
            this.quitSaveButton.Click += new System.EventHandler(this.quitSaveButton_Click);
            // 
            // updateGraphicsButton
            // 
            this.updateGraphicsButton.Location = new System.Drawing.Point(3, 4);
            this.updateGraphicsButton.Name = "updateGraphicsButton";
            this.updateGraphicsButton.Size = new System.Drawing.Size(112, 40);
            this.updateGraphicsButton.TabIndex = 144;
            this.updateGraphicsButton.Text = "Update Graphics";
            this.updateGraphicsButton.Click += new System.EventHandler(this.updateGraphics_Click_1);
            // 
            // UpdateGraphPanel
            // 
            this.UpdateGraphPanel.Anchor = ((System.Windows.Forms.AnchorStyles)((System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left)));
            this.UpdateGraphPanel.BorderStyle = System.Windows.Forms.BorderStyle.Fixed3D;
            this.UpdateGraphPanel.Controls.Add(this.SandOutputButton);
            this.UpdateGraphPanel.Controls.Add(this.updateGraphicsButton);
            this.UpdateGraphPanel.Location = new System.Drawing.Point(8, 239);
            this.UpdateGraphPanel.Name = "UpdateGraphPanel";
            this.UpdateGraphPanel.Size = new System.Drawing.Size(854, 45);
            this.UpdateGraphPanel.TabIndex = 145;
            this.UpdateGraphPanel.Visible = false;
            // 
            // SandOutputButton
            // 
            this.SandOutputButton.Location = new System.Drawing.Point(121, 4);
            this.SandOutputButton.Name = "SandOutputButton";
            this.SandOutputButton.Size = new System.Drawing.Size(112, 40);
            this.SandOutputButton.TabIndex = 145;
            this.SandOutputButton.Text = "PercentFullSand Output";
            this.SandOutputButton.Click += new System.EventHandler(this.SandOutputButton_Click);
            // 
            // ViewTabsCheck
            // 
            this.ViewTabsCheck.Anchor = ((System.Windows.Forms.AnchorStyles)((System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left)));
            this.ViewTabsCheck.AutoSize = true;
            this.ViewTabsCheck.Checked = true;
            this.ViewTabsCheck.CheckState = System.Windows.Forms.CheckState.Checked;
            this.ViewTabsCheck.Location = new System.Drawing.Point(455, 469);
            this.ViewTabsCheck.Name = "ViewTabsCheck";
            this.ViewTabsCheck.Size = new System.Drawing.Size(82, 17);
            this.ViewTabsCheck.TabIndex = 151;
            this.ViewTabsCheck.Text = "View Tabs?";
            this.ViewTabsCheck.UseVisualStyleBackColor = true;
            // 
            // trackBar1
            // 
            this.trackBar1.AutoSize = false;
            this.trackBar1.Location = new System.Drawing.Point(54, 9);
            this.trackBar1.Name = "trackBar1";
            this.trackBar1.Size = new System.Drawing.Size(104, 20);
            this.trackBar1.TabIndex = 149;
            this.trackBar1.Scroll += new System.EventHandler(this.trackBar1_Scroll);
            // 
            // Graphic_ContrastSlider
            // 
            this.Graphic_ContrastSlider.Controls.Add(this.ContrastLab);
            this.Graphic_ContrastSlider.Controls.Add(this.trackBar1);
            this.Graphic_ContrastSlider.Location = new System.Drawing.Point(8, -3);
            this.Graphic_ContrastSlider.Name = "Graphic_ContrastSlider";
            this.Graphic_ContrastSlider.Size = new System.Drawing.Size(164, 35);
            this.Graphic_ContrastSlider.TabIndex = 151;
            this.Graphic_ContrastSlider.TabStop = false;
            this.Graphic_ContrastSlider.Visible = false;
            // 
            // ContrastLab
            // 
            this.ContrastLab.AutoSize = true;
            this.ContrastLab.Location = new System.Drawing.Point(8, 14);
            this.ContrastLab.Name = "ContrastLab";
            this.ContrastLab.Size = new System.Drawing.Size(46, 13);
            this.ContrastLab.TabIndex = 152;
            this.ContrastLab.Text = "Contrast";
            // 
            // ZoomSlider
            // 
            this.ZoomSlider.Controls.Add(this.ZoomLab);
            this.ZoomSlider.Controls.Add(this.trackBar2);
            this.ZoomSlider.Location = new System.Drawing.Point(176, -3);
            this.ZoomSlider.Name = "ZoomSlider";
            this.ZoomSlider.Size = new System.Drawing.Size(156, 35);
            this.ZoomSlider.TabIndex = 152;
            this.ZoomSlider.TabStop = false;
            this.ZoomSlider.Visible = false;
            // 
            // ZoomLab
            // 
            this.ZoomLab.AutoSize = true;
            this.ZoomLab.Location = new System.Drawing.Point(8, 13);
            this.ZoomLab.Name = "ZoomLab";
            this.ZoomLab.Size = new System.Drawing.Size(34, 13);
            this.ZoomLab.TabIndex = 154;
            this.ZoomLab.Text = "Zoom";
            // 
            // trackBar2
            // 
            this.trackBar2.AutoSize = false;
            this.trackBar2.Location = new System.Drawing.Point(44, 9);
            this.trackBar2.Minimum = 1;
            this.trackBar2.Name = "trackBar2";
            this.trackBar2.Size = new System.Drawing.Size(104, 20);
            this.trackBar2.TabIndex = 153;
            this.trackBar2.Value = 5;
            this.trackBar2.Scroll += new System.EventHandler(this.trackBar2_Scroll);
            // 
            // pauseButton
            // 
            this.pauseButton.Anchor = ((System.Windows.Forms.AnchorStyles)((System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left)));
            this.pauseButton.Location = new System.Drawing.Point(206, 291);
            this.pauseButton.Name = "pauseButton";
            this.pauseButton.Size = new System.Drawing.Size(66, 24);
            this.pauseButton.TabIndex = 153;
            this.pauseButton.Text = "Pause";
            this.pauseButton.UseVisualStyleBackColor = true;
            this.pauseButton.Visible = false;
            this.pauseButton.Click += new System.EventHandler(this.pauseButton_Click);
            // 
            // resumeButton
            // 
            this.resumeButton.Anchor = ((System.Windows.Forms.AnchorStyles)((System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left)));
            this.resumeButton.Location = new System.Drawing.Point(278, 291);
            this.resumeButton.Name = "resumeButton";
            this.resumeButton.Size = new System.Drawing.Size(57, 24);
            this.resumeButton.TabIndex = 154;
            this.resumeButton.Text = "Resume";
            this.resumeButton.UseVisualStyleBackColor = true;
            this.resumeButton.Visible = false;
            this.resumeButton.Click += new System.EventHandler(this.resumeButton_Click);
            // 
            // DescriptionTab
            // 
            this.DescriptionTab.BackColor = System.Drawing.Color.White;
            this.DescriptionTab.Controls.Add(this.DescripTB);
            this.DescriptionTab.Location = new System.Drawing.Point(4, 22);
            this.DescriptionTab.Name = "DescriptionTab";
            this.DescriptionTab.Size = new System.Drawing.Size(1027, 255);
            this.DescriptionTab.TabIndex = 5;
            this.DescriptionTab.Text = "Description";
            // 
            // DescripTB
            // 
            this.DescripTB.BorderStyle = System.Windows.Forms.BorderStyle.None;
            this.DescripTB.Location = new System.Drawing.Point(9, 9);
            this.DescripTB.Multiline = true;
            this.DescripTB.Name = "DescripTB";
            this.DescripTB.Size = new System.Drawing.Size(825, 221);
            this.DescripTB.TabIndex = 0;
            // 
            // WaveTab
            // 
            this.WaveTab.BackColor = System.Drawing.SystemColors.Control;
            this.WaveTab.Controls.Add(this.AsymTB);
            this.WaveTab.Controls.Add(this.HighTB);
            this.WaveTab.Controls.Add(this.AsymLab);
            this.WaveTab.Controls.Add(this.HighLab);
            this.WaveTab.Controls.Add(this.label2);
            this.WaveTab.Controls.Add(this.UALab);
            this.WaveTab.Controls.Add(this.UA_WaveTick);
            this.WaveTab.Controls.Add(this.label1);
            this.WaveTab.Controls.Add(this.WaveBrowseButton);
            this.WaveTab.Controls.Add(this.WaveFileTB);
            this.WaveTab.Controls.Add(this.WPLoadTB);
            this.WaveTab.Controls.Add(this.WALoadTB);
            this.WaveTab.Controls.Add(this.WHLoadTB);
            this.WaveTab.Controls.Add(this.WPeriodTB);
            this.WaveTab.Controls.Add(this.WAngleTB);
            this.WaveTab.Controls.Add(this.WHeightTB);
            this.WaveTab.Controls.Add(this.WPLoadLab);
            this.WaveTab.Controls.Add(this.WALoadLab);
            this.WaveTab.Controls.Add(this.WHLoadLab);
            this.WaveTab.Controls.Add(this.ManWavLabel);
            this.WaveTab.Controls.Add(this.ManWavTick);
            this.WaveTab.Controls.Add(this.WavSourceTitle);
            this.WaveTab.Controls.Add(this.ManWavTitle);
            this.WaveTab.Controls.Add(this.LoadWaveTitle);
            this.WaveTab.Controls.Add(this.BinnedLabel);
            this.WaveTab.Controls.Add(this.BinnedTick);
            this.WaveTab.Controls.Add(this.WaveTickLabel);
            this.WaveTab.Controls.Add(this.WaveFileTick);
            this.WaveTab.Controls.Add(this.WPeriodLabel);
            this.WaveTab.Controls.Add(this.WAngleLabel);
            this.WaveTab.Controls.Add(this.WHeightLabel);
            this.WaveTab.Controls.Add(this.WaveFileLabel);
            this.WaveTab.Controls.Add(this.shapeContainer2);
            this.WaveTab.Location = new System.Drawing.Point(4, 22);
            this.WaveTab.Name = "WaveTab";
            this.WaveTab.Padding = new System.Windows.Forms.Padding(3);
            this.WaveTab.Size = new System.Drawing.Size(1027, 255);
            this.WaveTab.TabIndex = 10;
            this.WaveTab.Text = "Wave Climate";
            // 
            // AsymTB
            // 
            this.AsymTB.Location = new System.Drawing.Point(418, 193);
            this.AsymTB.Name = "AsymTB";
            this.AsymTB.Size = new System.Drawing.Size(120, 20);
            this.AsymTB.TabIndex = 193;
            this.AsymTB.Text = "-9999";
            // 
            // HighTB
            // 
            this.HighTB.Location = new System.Drawing.Point(418, 230);
            this.HighTB.Name = "HighTB";
            this.HighTB.Size = new System.Drawing.Size(120, 20);
            this.HighTB.TabIndex = 192;
            this.HighTB.Text = "-9999";
            // 
            // AsymLab
            // 
            this.AsymLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.AsymLab.ForeColor = System.Drawing.SystemColors.ControlText;
            this.AsymLab.Location = new System.Drawing.Point(280, 190);
            this.AsymLab.Name = "AsymLab";
            this.AsymLab.Size = new System.Drawing.Size(132, 24);
            this.AsymLab.TabIndex = 191;
            this.AsymLab.Text = "Wave Asymmetry (%):";
            this.AsymLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // HighLab
            // 
            this.HighLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.HighLab.ForeColor = System.Drawing.SystemColors.ControlText;
            this.HighLab.Location = new System.Drawing.Point(283, 227);
            this.HighLab.Name = "HighLab";
            this.HighLab.Size = new System.Drawing.Size(129, 24);
            this.HighLab.TabIndex = 190;
            this.HighLab.Text = "Wave Highness (%):";
            this.HighLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // label2
            // 
            this.label2.BackColor = System.Drawing.Color.Transparent;
            this.label2.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Italic))));
            this.label2.ForeColor = System.Drawing.SystemColors.ControlText;
            this.label2.Location = new System.Drawing.Point(183, 131);
            this.label2.Name = "label2";
            this.label2.Size = new System.Drawing.Size(34, 18);
            this.label2.TabIndex = 189;
            this.label2.Text = "OR";
            this.label2.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // UALab
            // 
            this.UALab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.UALab.ForeColor = System.Drawing.SystemColors.ControlText;
            this.UALab.Location = new System.Drawing.Point(25, 96);
            this.UALab.Name = "UALab";
            this.UALab.Size = new System.Drawing.Size(189, 32);
            this.UALab.TabIndex = 188;
            this.UALab.Text = "Wave Asymmetry and Highness";
            this.UALab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // UA_WaveTick
            // 
            this.UA_WaveTick.Checked = true;
            this.UA_WaveTick.CheckState = System.Windows.Forms.CheckState.Checked;
            this.UA_WaveTick.Location = new System.Drawing.Point(220, 105);
            this.UA_WaveTick.Name = "UA_WaveTick";
            this.UA_WaveTick.Size = new System.Drawing.Size(15, 14);
            this.UA_WaveTick.TabIndex = 187;
            this.UA_WaveTick.UseVisualStyleBackColor = true;
            this.UA_WaveTick.CheckedChanged += new System.EventHandler(this.UA_WaveTickTick_CheckedChanged);
            // 
            // label1
            // 
            this.label1.BackColor = System.Drawing.Color.Transparent;
            this.label1.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Italic))));
            this.label1.ForeColor = System.Drawing.SystemColors.GrayText;
            this.label1.Location = new System.Drawing.Point(180, 76);
            this.label1.Name = "label1";
            this.label1.Size = new System.Drawing.Size(34, 18);
            this.label1.TabIndex = 186;
            this.label1.Text = "OR";
            this.label1.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // WaveBrowseButton
            // 
            this.WaveBrowseButton.Enabled = false;
            this.WaveBrowseButton.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.WaveBrowseButton.Location = new System.Drawing.Point(833, 58);
            this.WaveBrowseButton.Name = "WaveBrowseButton";
            this.WaveBrowseButton.Size = new System.Drawing.Size(54, 20);
            this.WaveBrowseButton.TabIndex = 105;
            this.WaveBrowseButton.Text = "Browse";
            this.WaveBrowseButton.UseVisualStyleBackColor = true;
            this.WaveBrowseButton.Click += new System.EventHandler(this.WaveBrowseButton_Click);
            // 
            // WaveFileTB
            // 
            this.WaveFileTB.BackColor = System.Drawing.SystemColors.Control;
            this.WaveFileTB.Location = new System.Drawing.Point(716, 59);
            this.WaveFileTB.Name = "WaveFileTB";
            this.WaveFileTB.ReadOnly = true;
            this.WaveFileTB.Size = new System.Drawing.Size(120, 20);
            this.WaveFileTB.TabIndex = 104;
            this.WaveFileTB.Text = "WaveClimate_1.dat";
            // 
            // WPLoadTB
            // 
            this.WPLoadTB.Enabled = false;
            this.WPLoadTB.Location = new System.Drawing.Point(716, 135);
            this.WPLoadTB.Name = "WPLoadTB";
            this.WPLoadTB.ReadOnly = true;
            this.WPLoadTB.Size = new System.Drawing.Size(120, 20);
            this.WPLoadTB.TabIndex = 185;
            this.WPLoadTB.Text = "6.65";
            // 
            // WALoadTB
            // 
            this.WALoadTB.Enabled = false;
            this.WALoadTB.Location = new System.Drawing.Point(716, 98);
            this.WALoadTB.Name = "WALoadTB";
            this.WALoadTB.ReadOnly = true;
            this.WALoadTB.Size = new System.Drawing.Size(120, 20);
            this.WALoadTB.TabIndex = 184;
            this.WALoadTB.Text = "67.5";
            // 
            // WHLoadTB
            // 
            this.WHLoadTB.Enabled = false;
            this.WHLoadTB.Location = new System.Drawing.Point(716, 172);
            this.WHLoadTB.Name = "WHLoadTB";
            this.WHLoadTB.ReadOnly = true;
            this.WHLoadTB.Size = new System.Drawing.Size(120, 20);
            this.WHLoadTB.TabIndex = 183;
            this.WHLoadTB.Text = "1.85";
            // 
            // WPeriodTB
            // 
            this.WPeriodTB.Enabled = false;
            this.WPeriodTB.Location = new System.Drawing.Point(418, 96);
            this.WPeriodTB.Name = "WPeriodTB";
            this.WPeriodTB.ReadOnly = true;
            this.WPeriodTB.Size = new System.Drawing.Size(120, 20);
            this.WPeriodTB.TabIndex = 159;
            this.WPeriodTB.Text = "7.3";
            // 
            // WAngleTB
            // 
            this.WAngleTB.Enabled = false;
            this.WAngleTB.Location = new System.Drawing.Point(418, 59);
            this.WAngleTB.Name = "WAngleTB";
            this.WAngleTB.ReadOnly = true;
            this.WAngleTB.Size = new System.Drawing.Size(120, 20);
            this.WAngleTB.TabIndex = 158;
            this.WAngleTB.Text = "45";
            // 
            // WHeightTB
            // 
            this.WHeightTB.Enabled = false;
            this.WHeightTB.Location = new System.Drawing.Point(418, 133);
            this.WHeightTB.Name = "WHeightTB";
            this.WHeightTB.ReadOnly = true;
            this.WHeightTB.Size = new System.Drawing.Size(120, 20);
            this.WHeightTB.TabIndex = 157;
            this.WHeightTB.Text = "0.9";
            // 
            // WPLoadLab
            // 
            this.WPLoadLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.WPLoadLab.Location = new System.Drawing.Point(606, 131);
            this.WPLoadLab.Name = "WPLoadLab";
            this.WPLoadLab.Size = new System.Drawing.Size(104, 24);
            this.WPLoadLab.TabIndex = 182;
            this.WPLoadLab.Text = "Wave Period:";
            this.WPLoadLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // WALoadLab
            // 
            this.WALoadLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.WALoadLab.Location = new System.Drawing.Point(606, 96);
            this.WALoadLab.Name = "WALoadLab";
            this.WALoadLab.Size = new System.Drawing.Size(104, 20);
            this.WALoadLab.TabIndex = 181;
            this.WALoadLab.Text = "Wave Angle:";
            this.WALoadLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // WHLoadLab
            // 
            this.WHLoadLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.WHLoadLab.Location = new System.Drawing.Point(606, 168);
            this.WHLoadLab.Name = "WHLoadLab";
            this.WHLoadLab.Size = new System.Drawing.Size(104, 24);
            this.WHLoadLab.TabIndex = 180;
            this.WHLoadLab.Text = "Wave Height:";
            this.WHLoadLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // ManWavLabel
            // 
            this.ManWavLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.ManWavLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.ManWavLabel.Location = new System.Drawing.Point(28, 40);
            this.ManWavLabel.Name = "ManWavLabel";
            this.ManWavLabel.Size = new System.Drawing.Size(189, 32);
            this.ManWavLabel.TabIndex = 179;
            this.ManWavLabel.Text = "Manual Entry";
            this.ManWavLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // ManWavTick
            // 
            this.ManWavTick.Location = new System.Drawing.Point(223, 51);
            this.ManWavTick.Name = "ManWavTick";
            this.ManWavTick.Size = new System.Drawing.Size(15, 14);
            this.ManWavTick.TabIndex = 178;
            this.ManWavTick.UseVisualStyleBackColor = true;
            this.ManWavTick.CheckedChanged += new System.EventHandler(this.ManWavTick_CheckedChanged);
            // 
            // WavSourceTitle
            // 
            this.WavSourceTitle.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.WavSourceTitle.Location = new System.Drawing.Point(34, 10);
            this.WavSourceTitle.Name = "WavSourceTitle";
            this.WavSourceTitle.Size = new System.Drawing.Size(226, 32);
            this.WavSourceTitle.TabIndex = 177;
            this.WavSourceTitle.Text = "Wave Climate Source";
            this.WavSourceTitle.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // ManWavTitle
            // 
            this.ManWavTitle.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.ManWavTitle.Location = new System.Drawing.Point(308, 10);
            this.ManWavTitle.Name = "ManWavTitle";
            this.ManWavTitle.Size = new System.Drawing.Size(268, 32);
            this.ManWavTitle.TabIndex = 176;
            this.ManWavTitle.Text = "Enter Wave Climate";
            this.ManWavTitle.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // LoadWaveTitle
            // 
            this.LoadWaveTitle.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.LoadWaveTitle.Location = new System.Drawing.Point(597, 10);
            this.LoadWaveTitle.Name = "LoadWaveTitle";
            this.LoadWaveTitle.Size = new System.Drawing.Size(311, 32);
            this.LoadWaveTitle.TabIndex = 175;
            this.LoadWaveTitle.Text = "Load Wave File";
            this.LoadWaveTitle.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // BinnedLabel
            // 
            this.BinnedLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Italic))));
            this.BinnedLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.BinnedLabel.Location = new System.Drawing.Point(25, 186);
            this.BinnedLabel.Name = "BinnedLabel";
            this.BinnedLabel.Size = new System.Drawing.Size(189, 32);
            this.BinnedLabel.TabIndex = 155;
            this.BinnedLabel.Text = "Binned Wave Climate File";
            this.BinnedLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            this.BinnedLabel.Visible = false;
            // 
            // BinnedTick
            // 
            this.BinnedTick.Enabled = false;
            this.BinnedTick.Location = new System.Drawing.Point(220, 196);
            this.BinnedTick.Name = "BinnedTick";
            this.BinnedTick.Size = new System.Drawing.Size(15, 14);
            this.BinnedTick.TabIndex = 154;
            this.BinnedTick.UseVisualStyleBackColor = true;
            this.BinnedTick.Visible = false;
            // 
            // WaveTickLabel
            // 
            this.WaveTickLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.WaveTickLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.WaveTickLabel.Location = new System.Drawing.Point(25, 149);
            this.WaveTickLabel.Name = "WaveTickLabel";
            this.WaveTickLabel.Size = new System.Drawing.Size(189, 32);
            this.WaveTickLabel.TabIndex = 153;
            this.WaveTickLabel.Text = "Load Wave Climate from File";
            this.WaveTickLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // WaveFileTick
            // 
            this.WaveFileTick.Location = new System.Drawing.Point(220, 159);
            this.WaveFileTick.Name = "WaveFileTick";
            this.WaveFileTick.Size = new System.Drawing.Size(15, 14);
            this.WaveFileTick.TabIndex = 152;
            this.WaveFileTick.UseVisualStyleBackColor = true;
            this.WaveFileTick.CheckedChanged += new System.EventHandler(this.WaveFileTick_CheckedChanged);
            // 
            // WPeriodLabel
            // 
            this.WPeriodLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.WPeriodLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.WPeriodLabel.Location = new System.Drawing.Point(308, 93);
            this.WPeriodLabel.Name = "WPeriodLabel";
            this.WPeriodLabel.Size = new System.Drawing.Size(104, 24);
            this.WPeriodLabel.TabIndex = 110;
            this.WPeriodLabel.Text = "Wave Period:";
            this.WPeriodLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // WAngleLabel
            // 
            this.WAngleLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.WAngleLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.WAngleLabel.Location = new System.Drawing.Point(308, 58);
            this.WAngleLabel.Name = "WAngleLabel";
            this.WAngleLabel.Size = new System.Drawing.Size(104, 20);
            this.WAngleLabel.TabIndex = 108;
            this.WAngleLabel.Text = "Wave Angle:";
            this.WAngleLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // WHeightLabel
            // 
            this.WHeightLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.WHeightLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.WHeightLabel.Location = new System.Drawing.Point(308, 130);
            this.WHeightLabel.Name = "WHeightLabel";
            this.WHeightLabel.Size = new System.Drawing.Size(104, 24);
            this.WHeightLabel.TabIndex = 106;
            this.WHeightLabel.Text = "Wave Height:";
            this.WHeightLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // WaveFileLabel
            // 
            this.WaveFileLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.WaveFileLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.WaveFileLabel.Location = new System.Drawing.Point(590, 56);
            this.WaveFileLabel.Name = "WaveFileLabel";
            this.WaveFileLabel.Size = new System.Drawing.Size(120, 24);
            this.WaveFileLabel.TabIndex = 103;
            this.WaveFileLabel.Text = "Wave Climate File:";
            this.WaveFileLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // shapeContainer2
            // 
            this.shapeContainer2.Location = new System.Drawing.Point(3, 3);
            this.shapeContainer2.Margin = new System.Windows.Forms.Padding(0);
            this.shapeContainer2.Name = "shapeContainer2";
            this.shapeContainer2.Shapes.AddRange(new Microsoft.VisualBasic.PowerPacks.Shape[] {
            this.lineShape3,
            this.lineShape2});
            this.shapeContainer2.Size = new System.Drawing.Size(1021, 249);
            this.shapeContainer2.TabIndex = 160;
            this.shapeContainer2.TabStop = false;
            // 
            // lineShape3
            // 
            this.lineShape3.BorderColor = System.Drawing.SystemColors.ControlDarkDark;
            this.lineShape3.Name = "lineShape3";
            this.lineShape3.X1 = 574;
            this.lineShape3.X2 = 574;
            this.lineShape3.Y1 = 12;
            this.lineShape3.Y2 = 279;
            // 
            // lineShape2
            // 
            this.lineShape2.BorderColor = System.Drawing.SystemColors.ControlDarkDark;
            this.lineShape2.Name = "lineShape2";
            this.lineShape2.X1 = 275;
            this.lineShape2.X2 = 275;
            this.lineShape2.Y1 = 11;
            this.lineShape2.Y2 = 278;
            // 
            // DEMTab
            // 
            this.DEMTab.BackColor = System.Drawing.SystemColors.Control;
            this.DEMTab.Controls.Add(this.label3);
            this.DEMTab.Controls.Add(this.InitPertLab);
            this.DEMTab.Controls.Add(this.InitPertTick);
            this.DEMTab.Controls.Add(this.PertLab);
            this.DEMTab.Controls.Add(this.PertTick);
            this.DEMTab.Controls.Add(this.orText);
            this.DEMTab.Controls.Add(this.DEMDimTitle);
            this.DEMTab.Controls.Add(this.DEMSourceTitle);
            this.DEMTab.Controls.Add(this.RowsTB);
            this.DEMTab.Controls.Add(this.RowLabel);
            this.DEMTab.Controls.Add(this.ColLabel);
            this.DEMTab.Controls.Add(this.ColumnTB);
            this.DEMTab.Controls.Add(this.BlockLabel);
            this.DEMTab.Controls.Add(this.BlockTick);
            this.DEMTab.Controls.Add(this.WigglyLabel);
            this.DEMTab.Controls.Add(this.WigglyTick);
            this.DEMTab.Controls.Add(this.NormLabel);
            this.DEMTab.Controls.Add(this.NormTick);
            this.DEMTab.Controls.Add(this.CompDEMLabel);
            this.DEMTab.Controls.Add(this.CompDEMTick);
            this.DEMTab.Controls.Add(this.DEMLabel);
            this.DEMTab.Controls.Add(this.DEMTick);
            this.DEMTab.Controls.Add(this.DEMBrowseButton);
            this.DEMTab.Controls.Add(this.DEMTextBox);
            this.DEMTab.Controls.Add(this.shapeContainer1);
            this.DEMTab.Location = new System.Drawing.Point(4, 22);
            this.DEMTab.Name = "DEMTab";
            this.DEMTab.Size = new System.Drawing.Size(1027, 255);
            this.DEMTab.TabIndex = 0;
            this.DEMTab.Text = "DEM";
            // 
            // label3
            // 
            this.label3.Font = new System.Drawing.Font("Microsoft Sans Serif", 6F, System.Drawing.FontStyle.Italic);
            this.label3.ForeColor = System.Drawing.SystemColors.GrayText;
            this.label3.Location = new System.Drawing.Point(34, 126);
            this.label3.Name = "label3";
            this.label3.Size = new System.Drawing.Size(155, 32);
            this.label3.TabIndex = 185;
            this.label3.Text = "Note: Computer Generated DEMs are not enabled in this version";
            this.label3.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // InitPertLab
            // 
            this.InitPertLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.InitPertLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.InitPertLab.Location = new System.Drawing.Point(186, 131);
            this.InitPertLab.Name = "InitPertLab";
            this.InitPertLab.Size = new System.Drawing.Size(101, 32);
            this.InitPertLab.TabIndex = 184;
            this.InitPertLab.Text = "Initial Pert:";
            this.InitPertLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // InitPertTick
            // 
            this.InitPertTick.Enabled = false;
            this.InitPertTick.Location = new System.Drawing.Point(293, 141);
            this.InitPertTick.Name = "InitPertTick";
            this.InitPertTick.Size = new System.Drawing.Size(15, 14);
            this.InitPertTick.TabIndex = 183;
            this.InitPertTick.UseVisualStyleBackColor = true;
            this.InitPertTick.CheckedChanged += new System.EventHandler(this.InitPertTick_CheckedChanged);
            // 
            // PertLab
            // 
            this.PertLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.PertLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.PertLab.Location = new System.Drawing.Point(186, 168);
            this.PertLab.Name = "PertLab";
            this.PertLab.Size = new System.Drawing.Size(101, 32);
            this.PertLab.TabIndex = 182;
            this.PertLab.Text = "Pert:";
            this.PertLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // PertTick
            // 
            this.PertTick.Enabled = false;
            this.PertTick.Location = new System.Drawing.Point(293, 178);
            this.PertTick.Name = "PertTick";
            this.PertTick.Size = new System.Drawing.Size(15, 14);
            this.PertTick.TabIndex = 181;
            this.PertTick.UseVisualStyleBackColor = true;
            this.PertTick.CheckedChanged += new System.EventHandler(this.PertTick_CheckedChanged);
            // 
            // orText
            // 
            this.orText.BackColor = System.Drawing.Color.Transparent;
            this.orText.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Italic))));
            this.orText.ForeColor = System.Drawing.SystemColors.ControlText;
            this.orText.Location = new System.Drawing.Point(155, 74);
            this.orText.Name = "orText";
            this.orText.Size = new System.Drawing.Size(34, 18);
            this.orText.TabIndex = 177;
            this.orText.Text = "OR";
            this.orText.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // DEMDimTitle
            // 
            this.DEMDimTitle.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.DEMDimTitle.Location = new System.Drawing.Point(481, 6);
            this.DEMDimTitle.Name = "DEMDimTitle";
            this.DEMDimTitle.Size = new System.Drawing.Size(369, 32);
            this.DEMDimTitle.TabIndex = 175;
            this.DEMDimTitle.Text = "DEM Dimensions";
            this.DEMDimTitle.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // DEMSourceTitle
            // 
            this.DEMSourceTitle.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.DEMSourceTitle.Location = new System.Drawing.Point(9, 6);
            this.DEMSourceTitle.Name = "DEMSourceTitle";
            this.DEMSourceTitle.Size = new System.Drawing.Size(454, 32);
            this.DEMSourceTitle.TabIndex = 174;
            this.DEMSourceTitle.Text = "DEM Source";
            this.DEMSourceTitle.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // RowsTB
            // 
            this.RowsTB.Location = new System.Drawing.Point(638, 86);
            this.RowsTB.Name = "RowsTB";
            this.RowsTB.ReadOnly = true;
            this.RowsTB.Size = new System.Drawing.Size(142, 20);
            this.RowsTB.TabIndex = 172;
            this.RowsTB.Text = "200";
            // 
            // RowLabel
            // 
            this.RowLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F);
            this.RowLabel.Location = new System.Drawing.Point(502, 79);
            this.RowLabel.Name = "RowLabel";
            this.RowLabel.Size = new System.Drawing.Size(130, 32);
            this.RowLabel.TabIndex = 171;
            this.RowLabel.Text = "Number of Rows:";
            this.RowLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // ColLabel
            // 
            this.ColLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F);
            this.ColLabel.Location = new System.Drawing.Point(499, 41);
            this.ColLabel.Name = "ColLabel";
            this.ColLabel.Size = new System.Drawing.Size(133, 32);
            this.ColLabel.TabIndex = 170;
            this.ColLabel.Text = "Number of Columns:";
            this.ColLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // ColumnTB
            // 
            this.ColumnTB.Location = new System.Drawing.Point(638, 47);
            this.ColumnTB.Name = "ColumnTB";
            this.ColumnTB.ReadOnly = true;
            this.ColumnTB.Size = new System.Drawing.Size(142, 20);
            this.ColumnTB.TabIndex = 169;
            this.ColumnTB.Text = "300";
            // 
            // BlockLabel
            // 
            this.BlockLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.BlockLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.BlockLabel.Location = new System.Drawing.Point(227, 241);
            this.BlockLabel.Name = "BlockLabel";
            this.BlockLabel.Size = new System.Drawing.Size(60, 32);
            this.BlockLabel.TabIndex = 168;
            this.BlockLabel.Text = "Block:";
            this.BlockLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // BlockTick
            // 
            this.BlockTick.Enabled = false;
            this.BlockTick.Location = new System.Drawing.Point(293, 251);
            this.BlockTick.Name = "BlockTick";
            this.BlockTick.Size = new System.Drawing.Size(15, 14);
            this.BlockTick.TabIndex = 167;
            this.BlockTick.UseVisualStyleBackColor = true;
            this.BlockTick.CheckedChanged += new System.EventHandler(this.BlockTick_CheckedChanged);
            // 
            // WigglyLabel
            // 
            this.WigglyLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.WigglyLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.WigglyLabel.Location = new System.Drawing.Point(227, 205);
            this.WigglyLabel.Name = "WigglyLabel";
            this.WigglyLabel.Size = new System.Drawing.Size(60, 32);
            this.WigglyLabel.TabIndex = 166;
            this.WigglyLabel.Text = "Wiggly:";
            this.WigglyLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // WigglyTick
            // 
            this.WigglyTick.Enabled = false;
            this.WigglyTick.Location = new System.Drawing.Point(293, 215);
            this.WigglyTick.Name = "WigglyTick";
            this.WigglyTick.Size = new System.Drawing.Size(15, 14);
            this.WigglyTick.TabIndex = 165;
            this.WigglyTick.UseVisualStyleBackColor = true;
            this.WigglyTick.CheckedChanged += new System.EventHandler(this.WigglyTick_CheckedChanged);
            // 
            // NormLabel
            // 
            this.NormLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.NormLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.NormLabel.Location = new System.Drawing.Point(227, 94);
            this.NormLabel.Name = "NormLabel";
            this.NormLabel.Size = new System.Drawing.Size(60, 32);
            this.NormLabel.TabIndex = 164;
            this.NormLabel.Text = "Normal:";
            this.NormLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // NormTick
            // 
            this.NormTick.Enabled = false;
            this.NormTick.Location = new System.Drawing.Point(293, 104);
            this.NormTick.Name = "NormTick";
            this.NormTick.Size = new System.Drawing.Size(15, 14);
            this.NormTick.TabIndex = 163;
            this.NormTick.UseVisualStyleBackColor = true;
            this.NormTick.CheckedChanged += new System.EventHandler(this.NormTick_CheckedChanged);
            // 
            // CompDEMLabel
            // 
            this.CompDEMLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.CompDEMLabel.ForeColor = System.Drawing.SystemColors.GrayText;
            this.CompDEMLabel.Location = new System.Drawing.Point(3, 94);
            this.CompDEMLabel.Name = "CompDEMLabel";
            this.CompDEMLabel.Size = new System.Drawing.Size(189, 32);
            this.CompDEMLabel.TabIndex = 162;
            this.CompDEMLabel.Text = "Computer Generated DEM";
            this.CompDEMLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // CompDEMTick
            // 
            this.CompDEMTick.Enabled = false;
            this.CompDEMTick.Location = new System.Drawing.Point(198, 104);
            this.CompDEMTick.Name = "CompDEMTick";
            this.CompDEMTick.Size = new System.Drawing.Size(15, 14);
            this.CompDEMTick.TabIndex = 161;
            this.CompDEMTick.UseVisualStyleBackColor = true;
            this.CompDEMTick.CheckedChanged += new System.EventHandler(this.CompDEMTick_CheckedChanged);
            // 
            // DEMLabel
            // 
            this.DEMLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.DEMLabel.Location = new System.Drawing.Point(3, 40);
            this.DEMLabel.Name = "DEMLabel";
            this.DEMLabel.Size = new System.Drawing.Size(189, 32);
            this.DEMLabel.TabIndex = 160;
            this.DEMLabel.Text = "Load from DEM File";
            this.DEMLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // DEMTick
            // 
            this.DEMTick.Checked = true;
            this.DEMTick.CheckState = System.Windows.Forms.CheckState.Checked;
            this.DEMTick.Location = new System.Drawing.Point(198, 51);
            this.DEMTick.Name = "DEMTick";
            this.DEMTick.Size = new System.Drawing.Size(15, 14);
            this.DEMTick.TabIndex = 159;
            this.DEMTick.UseVisualStyleBackColor = true;
            this.DEMTick.CheckedChanged += new System.EventHandler(this.DEMTick_CheckedChanged);
            // 
            // DEMBrowseButton
            // 
            this.DEMBrowseButton.Location = new System.Drawing.Point(385, 47);
            this.DEMBrowseButton.Name = "DEMBrowseButton";
            this.DEMBrowseButton.Size = new System.Drawing.Size(54, 20);
            this.DEMBrowseButton.TabIndex = 102;
            this.DEMBrowseButton.Text = "Browse";
            this.DEMBrowseButton.UseVisualStyleBackColor = true;
            this.DEMBrowseButton.Click += new System.EventHandler(this.DEMFileExplorer_Click);
            // 
            // DEMTextBox
            // 
            this.DEMTextBox.Location = new System.Drawing.Point(246, 47);
            this.DEMTextBox.Name = "DEMTextBox";
            this.DEMTextBox.Size = new System.Drawing.Size(142, 20);
            this.DEMTextBox.TabIndex = 100;
            this.DEMTextBox.Text = "Paper_coast_4.txt";
            // 
            // shapeContainer1
            // 
            this.shapeContainer1.Location = new System.Drawing.Point(0, 0);
            this.shapeContainer1.Margin = new System.Windows.Forms.Padding(0);
            this.shapeContainer1.Name = "shapeContainer1";
            this.shapeContainer1.Shapes.AddRange(new Microsoft.VisualBasic.PowerPacks.Shape[] {
            this.lineShape1});
            this.shapeContainer1.Size = new System.Drawing.Size(1027, 255);
            this.shapeContainer1.TabIndex = 173;
            this.shapeContainer1.TabStop = false;
            // 
            // lineShape1
            // 
            this.lineShape1.BorderColor = System.Drawing.SystemColors.ControlDarkDark;
            this.lineShape1.Name = "lineShape1";
            this.lineShape1.X1 = 475;
            this.lineShape1.X2 = 475;
            this.lineShape1.Y1 = 14;
            this.lineShape1.Y2 = 204;
            // 
            // MainWindowTabs
            // 
            this.MainWindowTabs.Anchor = ((System.Windows.Forms.AnchorStyles)((((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Bottom) 
            | System.Windows.Forms.AnchorStyles.Left) 
            | System.Windows.Forms.AnchorStyles.Right)));
            this.MainWindowTabs.Controls.Add(this.DEMTab);
            this.MainWindowTabs.Controls.Add(this.WaveTab);
            this.MainWindowTabs.Controls.Add(this.TideTab);
            this.MainWindowTabs.Controls.Add(this.ErosionTab);
            this.MainWindowTabs.Controls.Add(this.SourceSinkTab);
            this.MainWindowTabs.Controls.Add(this.Outputs);
            this.MainWindowTabs.Controls.Add(this.DescriptionTab);
            this.MainWindowTabs.Location = new System.Drawing.Point(8, 3);
            this.MainWindowTabs.MinimumSize = new System.Drawing.Size(0, 269);
            this.MainWindowTabs.Name = "MainWindowTabs";
            this.MainWindowTabs.SelectedIndex = 0;
            this.MainWindowTabs.Size = new System.Drawing.Size(1035, 281);
            this.MainWindowTabs.TabIndex = 143;
            // 
            // TideTab
            // 
            this.TideTab.BackColor = System.Drawing.SystemColors.Control;
            this.TideTab.Controls.Add(this.StepSLR_Lab);
            this.TideTab.Controls.Add(this.StepSLR_Tick);
            this.TideTab.Controls.Add(this.DoSLRLab);
            this.TideTab.Controls.Add(this.DoSLRTick);
            this.TideTab.Controls.Add(this.RateSLR_TB);
            this.TideTab.Controls.Add(this.RateSLRLab);
            this.TideTab.Controls.Add(this.SLR_TB);
            this.TideTab.Controls.Add(this.SLRLab);
            this.TideTab.Controls.Add(this.SLRTitle);
            this.TideTab.Controls.Add(this.TidesTitle);
            this.TideTab.Controls.Add(this.DoTidesLabel);
            this.TideTab.Controls.Add(this.DoTidesTick);
            this.TideTab.Controls.Add(this.HighTideTB);
            this.TideTab.Controls.Add(this.HighTideLab);
            this.TideTab.Controls.Add(this.LowTideTB);
            this.TideTab.Controls.Add(this.LowTideLab);
            this.TideTab.Controls.Add(this.shapeContainer5);
            this.TideTab.Location = new System.Drawing.Point(4, 22);
            this.TideTab.Name = "TideTab";
            this.TideTab.Padding = new System.Windows.Forms.Padding(3);
            this.TideTab.Size = new System.Drawing.Size(1027, 255);
            this.TideTab.TabIndex = 11;
            this.TideTab.Text = "Water Level";
            // 
            // StepSLR_Lab
            // 
            this.StepSLR_Lab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.StepSLR_Lab.ForeColor = System.Drawing.SystemColors.ControlText;
            this.StepSLR_Lab.Location = new System.Drawing.Point(487, 94);
            this.StepSLR_Lab.Name = "StepSLR_Lab";
            this.StepSLR_Lab.Size = new System.Drawing.Size(136, 32);
            this.StepSLR_Lab.TabIndex = 192;
            this.StepSLR_Lab.Text = "Stepped SLR";
            this.StepSLR_Lab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // StepSLR_Tick
            // 
            this.StepSLR_Tick.Location = new System.Drawing.Point(629, 105);
            this.StepSLR_Tick.Name = "StepSLR_Tick";
            this.StepSLR_Tick.Size = new System.Drawing.Size(15, 14);
            this.StepSLR_Tick.TabIndex = 191;
            this.StepSLR_Tick.UseVisualStyleBackColor = true;
            // 
            // DoSLRLab
            // 
            this.DoSLRLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.DoSLRLab.ForeColor = System.Drawing.SystemColors.ControlText;
            this.DoSLRLab.Location = new System.Drawing.Point(487, 53);
            this.DoSLRLab.Name = "DoSLRLab";
            this.DoSLRLab.Size = new System.Drawing.Size(136, 32);
            this.DoSLRLab.TabIndex = 190;
            this.DoSLRLab.Text = "Run With SLR";
            this.DoSLRLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // DoSLRTick
            // 
            this.DoSLRTick.Checked = true;
            this.DoSLRTick.CheckState = System.Windows.Forms.CheckState.Checked;
            this.DoSLRTick.Location = new System.Drawing.Point(629, 64);
            this.DoSLRTick.Name = "DoSLRTick";
            this.DoSLRTick.Size = new System.Drawing.Size(15, 14);
            this.DoSLRTick.TabIndex = 189;
            this.DoSLRTick.UseVisualStyleBackColor = true;
            this.DoSLRTick.CheckedChanged += new System.EventHandler(this.DoSLRTick_CheckedChanged);
            // 
            // RateSLR_TB
            // 
            this.RateSLR_TB.Location = new System.Drawing.Point(629, 176);
            this.RateSLR_TB.Name = "RateSLR_TB";
            this.RateSLR_TB.Size = new System.Drawing.Size(120, 20);
            this.RateSLR_TB.TabIndex = 188;
            this.RateSLR_TB.Text = "3000";
            // 
            // RateSLRLab
            // 
            this.RateSLRLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.RateSLRLab.ForeColor = System.Drawing.SystemColors.ControlText;
            this.RateSLRLab.Location = new System.Drawing.Point(465, 175);
            this.RateSLRLab.Name = "RateSLRLab";
            this.RateSLRLab.Size = new System.Drawing.Size(158, 20);
            this.RateSLRLab.TabIndex = 187;
            this.RateSLRLab.Text = "Rate of SLR (yrs):";
            this.RateSLRLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // SLR_TB
            // 
            this.SLR_TB.Location = new System.Drawing.Point(629, 139);
            this.SLR_TB.Name = "SLR_TB";
            this.SLR_TB.Size = new System.Drawing.Size(120, 20);
            this.SLR_TB.TabIndex = 186;
            this.SLR_TB.Text = "60";
            // 
            // SLRLab
            // 
            this.SLRLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.SLRLab.ForeColor = System.Drawing.SystemColors.ControlText;
            this.SLRLab.Location = new System.Drawing.Point(482, 138);
            this.SLRLab.Name = "SLRLab";
            this.SLRLab.Size = new System.Drawing.Size(141, 20);
            this.SLRLab.TabIndex = 185;
            this.SLRLab.Text = "Sea Level Rise (m):";
            this.SLRLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // SLRTitle
            // 
            this.SLRTitle.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.SLRTitle.Location = new System.Drawing.Point(440, 15);
            this.SLRTitle.Name = "SLRTitle";
            this.SLRTitle.Size = new System.Drawing.Size(380, 32);
            this.SLRTitle.TabIndex = 183;
            this.SLRTitle.Text = "Sea Level Rise";
            this.SLRTitle.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // TidesTitle
            // 
            this.TidesTitle.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.TidesTitle.Location = new System.Drawing.Point(32, 15);
            this.TidesTitle.Name = "TidesTitle";
            this.TidesTitle.Size = new System.Drawing.Size(371, 32);
            this.TidesTitle.TabIndex = 182;
            this.TidesTitle.Text = "Tides";
            this.TidesTitle.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // DoTidesLabel
            // 
            this.DoTidesLabel.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold);
            this.DoTidesLabel.ForeColor = System.Drawing.SystemColors.ControlText;
            this.DoTidesLabel.Location = new System.Drawing.Point(80, 54);
            this.DoTidesLabel.Name = "DoTidesLabel";
            this.DoTidesLabel.Size = new System.Drawing.Size(136, 32);
            this.DoTidesLabel.TabIndex = 181;
            this.DoTidesLabel.Text = "Run With Tides";
            this.DoTidesLabel.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // DoTidesTick
            // 
            this.DoTidesTick.Checked = true;
            this.DoTidesTick.CheckState = System.Windows.Forms.CheckState.Checked;
            this.DoTidesTick.Location = new System.Drawing.Point(222, 65);
            this.DoTidesTick.Name = "DoTidesTick";
            this.DoTidesTick.Size = new System.Drawing.Size(15, 14);
            this.DoTidesTick.TabIndex = 180;
            this.DoTidesTick.UseVisualStyleBackColor = true;
            this.DoTidesTick.CheckedChanged += new System.EventHandler(this.DoTidesTick_CheckedChanged);
            // 
            // HighTideTB
            // 
            this.HighTideTB.Location = new System.Drawing.Point(222, 138);
            this.HighTideTB.Name = "HighTideTB";
            this.HighTideTB.Size = new System.Drawing.Size(120, 20);
            this.HighTideTB.TabIndex = 163;
            this.HighTideTB.Text = "0";
            // 
            // HighTideLab
            // 
            this.HighTideLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.HighTideLab.ForeColor = System.Drawing.SystemColors.ControlText;
            this.HighTideLab.Location = new System.Drawing.Point(83, 137);
            this.HighTideLab.Name = "HighTideLab";
            this.HighTideLab.Size = new System.Drawing.Size(133, 20);
            this.HighTideLab.TabIndex = 162;
            this.HighTideLab.Text = "High Tide (m):";
            this.HighTideLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // LowTideTB
            // 
            this.LowTideTB.Location = new System.Drawing.Point(222, 101);
            this.LowTideTB.Name = "LowTideTB";
            this.LowTideTB.Size = new System.Drawing.Size(120, 20);
            this.LowTideTB.TabIndex = 159;
            this.LowTideTB.Text = "0";
            // 
            // LowTideLab
            // 
            this.LowTideLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.LowTideLab.ForeColor = System.Drawing.SystemColors.ControlText;
            this.LowTideLab.Location = new System.Drawing.Point(112, 100);
            this.LowTideLab.Name = "LowTideLab";
            this.LowTideLab.Size = new System.Drawing.Size(104, 20);
            this.LowTideLab.TabIndex = 109;
            this.LowTideLab.Text = "Low Tide (m):";
            this.LowTideLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // shapeContainer5
            // 
            this.shapeContainer5.Location = new System.Drawing.Point(3, 3);
            this.shapeContainer5.Margin = new System.Windows.Forms.Padding(0);
            this.shapeContainer5.Name = "shapeContainer5";
            this.shapeContainer5.Shapes.AddRange(new Microsoft.VisualBasic.PowerPacks.Shape[] {
            this.lineShape6});
            this.shapeContainer5.Size = new System.Drawing.Size(1021, 249);
            this.shapeContainer5.TabIndex = 184;
            this.shapeContainer5.TabStop = false;
            // 
            // lineShape6
            // 
            this.lineShape6.BorderColor = System.Drawing.SystemColors.ControlDarkDark;
            this.lineShape6.Name = "lineShape6";
            this.lineShape6.X1 = 420;
            this.lineShape6.X2 = 420;
            this.lineShape6.Y1 = 38;
            this.lineShape6.Y2 = 204;
            // 
            // ErosionTab
            // 
            this.ErosionTab.BackColor = System.Drawing.SystemColors.Control;
            this.ErosionTab.Controls.Add(this.WeatheringTitle);
            this.ErosionTab.Controls.Add(this.ErosionTitle);
            this.ErosionTab.Controls.Add(this.RockWeatherTB);
            this.ErosionTab.Controls.Add(this.PercentSlowTB);
            this.ErosionTab.Controls.Add(this.PercentSlowLab);
            this.ErosionTab.Controls.Add(this.PercentFastTB);
            this.ErosionTab.Controls.Add(this.PercentFastLab);
            this.ErosionTab.Controls.Add(this.FastWeatherTB);
            this.ErosionTab.Controls.Add(this.FastWeatherLab);
            this.ErosionTab.Controls.Add(this.SlowWeatherTB);
            this.ErosionTab.Controls.Add(this.SlowWeatherLab);
            this.ErosionTab.Controls.Add(this.ErosRateTB);
            this.ErosionTab.Controls.Add(this.ErosRateLab);
            this.ErosionTab.Controls.Add(this.shapeContainer3);
            this.ErosionTab.Controls.Add(this.RockWeatherLab);
            this.ErosionTab.Location = new System.Drawing.Point(4, 22);
            this.ErosionTab.Name = "ErosionTab";
            this.ErosionTab.Padding = new System.Windows.Forms.Padding(3);
            this.ErosionTab.Size = new System.Drawing.Size(1027, 255);
            this.ErosionTab.TabIndex = 12;
            this.ErosionTab.Text = "Erosion & Weathering";
            // 
            // WeatheringTitle
            // 
            this.WeatheringTitle.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.WeatheringTitle.Location = new System.Drawing.Point(440, 15);
            this.WeatheringTitle.Name = "WeatheringTitle";
            this.WeatheringTitle.Size = new System.Drawing.Size(380, 32);
            this.WeatheringTitle.TabIndex = 178;
            this.WeatheringTitle.Text = "Weathering";
            this.WeatheringTitle.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // ErosionTitle
            // 
            this.ErosionTitle.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.ErosionTitle.Location = new System.Drawing.Point(32, 15);
            this.ErosionTitle.Name = "ErosionTitle";
            this.ErosionTitle.Size = new System.Drawing.Size(371, 32);
            this.ErosionTitle.TabIndex = 177;
            this.ErosionTitle.Text = "Erosion";
            this.ErosionTitle.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // RockWeatherTB
            // 
            this.RockWeatherTB.Location = new System.Drawing.Point(700, 64);
            this.RockWeatherTB.Name = "RockWeatherTB";
            this.RockWeatherTB.Size = new System.Drawing.Size(120, 20);
            this.RockWeatherTB.TabIndex = 173;
            this.RockWeatherTB.Text = "5.0";
            // 
            // PercentSlowTB
            // 
            this.PercentSlowTB.Location = new System.Drawing.Point(283, 149);
            this.PercentSlowTB.Name = "PercentSlowTB";
            this.PercentSlowTB.Size = new System.Drawing.Size(120, 20);
            this.PercentSlowTB.TabIndex = 169;
            this.PercentSlowTB.Text = "0.5";
            // 
            // PercentSlowLab
            // 
            this.PercentSlowLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.PercentSlowLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.PercentSlowLab.Location = new System.Drawing.Point(21, 148);
            this.PercentSlowLab.Name = "PercentSlowLab";
            this.PercentSlowLab.Size = new System.Drawing.Size(256, 20);
            this.PercentSlowLab.TabIndex = 168;
            this.PercentSlowLab.Text = "Percentage of Fine, Slow Eroding Material:";
            this.PercentSlowLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // PercentFastTB
            // 
            this.PercentFastTB.Location = new System.Drawing.Point(283, 106);
            this.PercentFastTB.Name = "PercentFastTB";
            this.PercentFastTB.Size = new System.Drawing.Size(120, 20);
            this.PercentFastTB.TabIndex = 167;
            this.PercentFastTB.Text = "0.5";
            // 
            // PercentFastLab
            // 
            this.PercentFastLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.PercentFastLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.PercentFastLab.Location = new System.Drawing.Point(29, 105);
            this.PercentFastLab.Name = "PercentFastLab";
            this.PercentFastLab.Size = new System.Drawing.Size(248, 20);
            this.PercentFastLab.TabIndex = 166;
            this.PercentFastLab.Text = "Percentage of Fine, Fast Eroding Material:";
            this.PercentFastLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // FastWeatherTB
            // 
            this.FastWeatherTB.Location = new System.Drawing.Point(700, 149);
            this.FastWeatherTB.Name = "FastWeatherTB";
            this.FastWeatherTB.Size = new System.Drawing.Size(120, 20);
            this.FastWeatherTB.TabIndex = 165;
            this.FastWeatherTB.Text = "1.5";
            // 
            // FastWeatherLab
            // 
            this.FastWeatherLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.FastWeatherLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.FastWeatherLab.Location = new System.Drawing.Point(471, 148);
            this.FastWeatherLab.Name = "FastWeatherLab";
            this.FastWeatherLab.Size = new System.Drawing.Size(223, 20);
            this.FastWeatherLab.TabIndex = 164;
            this.FastWeatherLab.Text = "Fast Weathering Coefficient:";
            this.FastWeatherLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // SlowWeatherTB
            // 
            this.SlowWeatherTB.Location = new System.Drawing.Point(700, 106);
            this.SlowWeatherTB.Name = "SlowWeatherTB";
            this.SlowWeatherTB.Size = new System.Drawing.Size(120, 20);
            this.SlowWeatherTB.TabIndex = 163;
            this.SlowWeatherTB.Text = "0.125";
            // 
            // SlowWeatherLab
            // 
            this.SlowWeatherLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.SlowWeatherLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.SlowWeatherLab.Location = new System.Drawing.Point(468, 105);
            this.SlowWeatherLab.Name = "SlowWeatherLab";
            this.SlowWeatherLab.Size = new System.Drawing.Size(226, 20);
            this.SlowWeatherLab.TabIndex = 162;
            this.SlowWeatherLab.Text = "Slow Weathering Coefficient:";
            this.SlowWeatherLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // ErosRateTB
            // 
            this.ErosRateTB.Location = new System.Drawing.Point(283, 64);
            this.ErosRateTB.Name = "ErosRateTB";
            this.ErosRateTB.Size = new System.Drawing.Size(120, 20);
            this.ErosRateTB.TabIndex = 161;
            this.ErosRateTB.Text = "2";
            // 
            // ErosRateLab
            // 
            this.ErosRateLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.ErosRateLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.ErosRateLab.Location = new System.Drawing.Point(93, 63);
            this.ErosRateLab.Name = "ErosRateLab";
            this.ErosRateLab.Size = new System.Drawing.Size(184, 20);
            this.ErosRateLab.TabIndex = 160;
            this.ErosRateLab.Text = "Erosion Rate Per Year (m):";
            this.ErosRateLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // shapeContainer3
            // 
            this.shapeContainer3.Location = new System.Drawing.Point(3, 3);
            this.shapeContainer3.Margin = new System.Windows.Forms.Padding(0);
            this.shapeContainer3.Name = "shapeContainer3";
            this.shapeContainer3.Shapes.AddRange(new Microsoft.VisualBasic.PowerPacks.Shape[] {
            this.lineShape4});
            this.shapeContainer3.Size = new System.Drawing.Size(1021, 249);
            this.shapeContainer3.TabIndex = 179;
            this.shapeContainer3.TabStop = false;
            // 
            // lineShape4
            // 
            this.lineShape4.BorderColor = System.Drawing.SystemColors.ControlDarkDark;
            this.lineShape4.Name = "lineShape4";
            this.lineShape4.X1 = 420;
            this.lineShape4.X2 = 420;
            this.lineShape4.Y1 = 14;
            this.lineShape4.Y2 = 180;
            // 
            // RockWeatherLab
            // 
            this.RockWeatherLab.BackColor = System.Drawing.Color.Transparent;
            this.RockWeatherLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.RockWeatherLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.RockWeatherLab.Location = new System.Drawing.Point(427, 63);
            this.RockWeatherLab.Name = "RockWeatherLab";
            this.RockWeatherLab.Size = new System.Drawing.Size(267, 20);
            this.RockWeatherLab.TabIndex = 172;
            this.RockWeatherLab.Text = "Elevation that Rock Weathering Occurs (m):";
            this.RockWeatherLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // SourceSinkTab
            // 
            this.SourceSinkTab.BackColor = System.Drawing.SystemColors.Control;
            this.SourceSinkTab.Controls.Add(this.SinkinessTB);
            this.SourceSinkTab.Controls.Add(this.SinkinessLab);
            this.SourceSinkTab.Controls.Add(this.YSourceTB);
            this.SourceSinkTab.Controls.Add(this.YSourceLab);
            this.SourceSinkTab.Controls.Add(this.XSourceTB);
            this.SourceSinkTab.Controls.Add(this.XSourceLab);
            this.SourceSinkTab.Controls.Add(this.ColSourceTick);
            this.SourceSinkTab.Controls.Add(this.ColSourceLab);
            this.SourceSinkTab.Controls.Add(this.YSinkTB);
            this.SourceSinkTab.Controls.Add(this.YSinkLab);
            this.SourceSinkTab.Controls.Add(this.XSinkTB);
            this.SourceSinkTab.Controls.Add(this.XSinkLab);
            this.SourceSinkTab.Controls.Add(this.ColSinkTick);
            this.SourceSinkTab.Controls.Add(this.ColSinkLab);
            this.SourceSinkTab.Controls.Add(this.SinkTick);
            this.SourceSinkTab.Controls.Add(this.SinkTickLab);
            this.SourceSinkTab.Controls.Add(this.SourceTick);
            this.SourceSinkTab.Controls.Add(this.SourceTickLab);
            this.SourceSinkTab.Controls.Add(this.NumSinkTB);
            this.SourceSinkTab.Controls.Add(this.NumSinkLab);
            this.SourceSinkTab.Controls.Add(this.SinksTab);
            this.SourceSinkTab.Controls.Add(this.SourcesTab);
            this.SourceSinkTab.Controls.Add(this.NumSourceTB);
            this.SourceSinkTab.Controls.Add(this.NumSourceLab);
            this.SourceSinkTab.Controls.Add(this.shapeContainer4);
            this.SourceSinkTab.Location = new System.Drawing.Point(4, 22);
            this.SourceSinkTab.Name = "SourceSinkTab";
            this.SourceSinkTab.Padding = new System.Windows.Forms.Padding(3);
            this.SourceSinkTab.Size = new System.Drawing.Size(1027, 255);
            this.SourceSinkTab.TabIndex = 13;
            this.SourceSinkTab.Text = "Sources & Sinks";
            // 
            // SinkinessTB
            // 
            this.SinkinessTB.Enabled = false;
            this.SinkinessTB.Location = new System.Drawing.Point(582, 142);
            this.SinkinessTB.Name = "SinkinessTB";
            this.SinkinessTB.ReadOnly = true;
            this.SinkinessTB.Size = new System.Drawing.Size(120, 20);
            this.SinkinessTB.TabIndex = 201;
            // 
            // SinkinessLab
            // 
            this.SinkinessLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.SinkinessLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.SinkinessLab.Location = new System.Drawing.Point(441, 141);
            this.SinkinessLab.Name = "SinkinessLab";
            this.SinkinessLab.Size = new System.Drawing.Size(135, 20);
            this.SinkinessLab.TabIndex = 200;
            this.SinkinessLab.Text = "Sinkiness (%):";
            this.SinkinessLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // YSourceTB
            // 
            this.YSourceTB.Enabled = false;
            this.YSourceTB.Location = new System.Drawing.Point(169, 177);
            this.YSourceTB.Name = "YSourceTB";
            this.YSourceTB.ReadOnly = true;
            this.YSourceTB.Size = new System.Drawing.Size(235, 20);
            this.YSourceTB.TabIndex = 199;
            this.CoordTT.SetToolTip(this.YSourceTB, "Comma Seperated (e.g. 1, 2, 3, 4)");
            // 
            // YSourceLab
            // 
            this.YSourceLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.YSourceLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.YSourceLab.Location = new System.Drawing.Point(27, 176);
            this.YSourceLab.Name = "YSourceLab";
            this.YSourceLab.Size = new System.Drawing.Size(136, 20);
            this.YSourceLab.TabIndex = 198;
            this.YSourceLab.Text = "Y-Coordinate(s):";
            this.YSourceLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // XSourceTB
            // 
            this.XSourceTB.Enabled = false;
            this.XSourceTB.Location = new System.Drawing.Point(169, 143);
            this.XSourceTB.Name = "XSourceTB";
            this.XSourceTB.ReadOnly = true;
            this.XSourceTB.Size = new System.Drawing.Size(235, 20);
            this.XSourceTB.TabIndex = 197;
            this.CoordTT.SetToolTip(this.XSourceTB, "Comma Seperated (e.g. 1, 2, 3, 4)");
            // 
            // XSourceLab
            // 
            this.XSourceLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.XSourceLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.XSourceLab.Location = new System.Drawing.Point(24, 142);
            this.XSourceLab.Name = "XSourceLab";
            this.XSourceLab.Size = new System.Drawing.Size(139, 20);
            this.XSourceLab.TabIndex = 196;
            this.XSourceLab.Text = "X-Coordinate(s):";
            this.XSourceLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // ColSourceTick
            // 
            this.ColSourceTick.Enabled = false;
            this.ColSourceTick.Location = new System.Drawing.Point(169, 75);
            this.ColSourceTick.Name = "ColSourceTick";
            this.ColSourceTick.Size = new System.Drawing.Size(15, 14);
            this.ColSourceTick.TabIndex = 195;
            this.ColSourceTick.UseVisualStyleBackColor = true;
            this.ColSourceTick.CheckedChanged += new System.EventHandler(this.ColSourceTick_CheckedChanged);
            // 
            // ColSourceLab
            // 
            this.ColSourceLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.ColSourceLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.ColSourceLab.Location = new System.Drawing.Point(18, 64);
            this.ColSourceLab.Name = "ColSourceLab";
            this.ColSourceLab.Size = new System.Drawing.Size(145, 35);
            this.ColSourceLab.TabIndex = 194;
            this.ColSourceLab.Text = "Source To Span Whole Column";
            this.ColSourceLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // YSinkTB
            // 
            this.YSinkTB.Enabled = false;
            this.YSinkTB.Location = new System.Drawing.Point(582, 207);
            this.YSinkTB.Name = "YSinkTB";
            this.YSinkTB.ReadOnly = true;
            this.YSinkTB.Size = new System.Drawing.Size(235, 20);
            this.YSinkTB.TabIndex = 193;
            this.CoordTT.SetToolTip(this.YSinkTB, "Comma Seperated (e.g. 1, 2, 3, 4)");
            // 
            // YSinkLab
            // 
            this.YSinkLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.YSinkLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.YSinkLab.Location = new System.Drawing.Point(460, 206);
            this.YSinkLab.Name = "YSinkLab";
            this.YSinkLab.Size = new System.Drawing.Size(116, 20);
            this.YSinkLab.TabIndex = 192;
            this.YSinkLab.Text = "Y-Coordinate(s):";
            this.YSinkLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // XSinkTB
            // 
            this.XSinkTB.Enabled = false;
            this.XSinkTB.Location = new System.Drawing.Point(582, 177);
            this.XSinkTB.Name = "XSinkTB";
            this.XSinkTB.ReadOnly = true;
            this.XSinkTB.Size = new System.Drawing.Size(235, 20);
            this.XSinkTB.TabIndex = 191;
            this.CoordTT.SetToolTip(this.XSinkTB, "Comma Seperated (e.g. 1, 2, 3, 4)");
            // 
            // XSinkLab
            // 
            this.XSinkLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.XSinkLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.XSinkLab.Location = new System.Drawing.Point(444, 176);
            this.XSinkLab.Name = "XSinkLab";
            this.XSinkLab.Size = new System.Drawing.Size(132, 20);
            this.XSinkLab.TabIndex = 190;
            this.XSinkLab.Text = "X-Coordinate(s):";
            this.XSinkLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // ColSinkTick
            // 
            this.ColSinkTick.Enabled = false;
            this.ColSinkTick.Location = new System.Drawing.Point(582, 75);
            this.ColSinkTick.Name = "ColSinkTick";
            this.ColSinkTick.Size = new System.Drawing.Size(15, 14);
            this.ColSinkTick.TabIndex = 189;
            this.ColSinkTick.UseVisualStyleBackColor = true;
            this.ColSinkTick.CheckedChanged += new System.EventHandler(this.ColSinkTick_CheckedChanged);
            // 
            // ColSinkLab
            // 
            this.ColSinkLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.ColSinkLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.ColSinkLab.Location = new System.Drawing.Point(434, 64);
            this.ColSinkLab.Name = "ColSinkLab";
            this.ColSinkLab.Size = new System.Drawing.Size(142, 35);
            this.ColSinkLab.TabIndex = 188;
            this.ColSinkLab.Text = "Sink To Span Whole Column";
            this.ColSinkLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // SinkTick
            // 
            this.SinkTick.Location = new System.Drawing.Point(582, 40);
            this.SinkTick.Name = "SinkTick";
            this.SinkTick.Size = new System.Drawing.Size(15, 14);
            this.SinkTick.TabIndex = 187;
            this.SinkTick.UseVisualStyleBackColor = true;
            this.SinkTick.CheckedChanged += new System.EventHandler(this.SinkTick_CheckedChanged);
            // 
            // SinkTickLab
            // 
            this.SinkTickLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.SinkTickLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.SinkTickLab.Location = new System.Drawing.Point(437, 36);
            this.SinkTickLab.Name = "SinkTickLab";
            this.SinkTickLab.Size = new System.Drawing.Size(139, 20);
            this.SinkTickLab.TabIndex = 186;
            this.SinkTickLab.Text = "Include Sinks";
            this.SinkTickLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // SourceTick
            // 
            this.SourceTick.Location = new System.Drawing.Point(169, 40);
            this.SourceTick.Name = "SourceTick";
            this.SourceTick.Size = new System.Drawing.Size(15, 14);
            this.SourceTick.TabIndex = 185;
            this.SourceTick.UseVisualStyleBackColor = true;
            this.SourceTick.CheckedChanged += new System.EventHandler(this.SourceTick_CheckedChanged);
            // 
            // SourceTickLab
            // 
            this.SourceTickLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.SourceTickLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.SourceTickLab.Location = new System.Drawing.Point(10, 36);
            this.SourceTickLab.Name = "SourceTickLab";
            this.SourceTickLab.Size = new System.Drawing.Size(153, 20);
            this.SourceTickLab.TabIndex = 184;
            this.SourceTickLab.Text = "Include Sources";
            this.SourceTickLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // NumSinkTB
            // 
            this.NumSinkTB.Enabled = false;
            this.NumSinkTB.Location = new System.Drawing.Point(582, 107);
            this.NumSinkTB.Name = "NumSinkTB";
            this.NumSinkTB.ReadOnly = true;
            this.NumSinkTB.Size = new System.Drawing.Size(120, 20);
            this.NumSinkTB.TabIndex = 183;
            // 
            // NumSinkLab
            // 
            this.NumSinkLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.NumSinkLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.NumSinkLab.Location = new System.Drawing.Point(441, 106);
            this.NumSinkLab.Name = "NumSinkLab";
            this.NumSinkLab.Size = new System.Drawing.Size(135, 20);
            this.NumSinkLab.TabIndex = 182;
            this.NumSinkLab.Text = "Number of Sinks:";
            this.NumSinkLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // SinksTab
            // 
            this.SinksTab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.SinksTab.Location = new System.Drawing.Point(433, 4);
            this.SinksTab.Name = "SinksTab";
            this.SinksTab.Size = new System.Drawing.Size(406, 32);
            this.SinksTab.TabIndex = 180;
            this.SinksTab.Text = "Sinks";
            this.SinksTab.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // SourcesTab
            // 
            this.SourcesTab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, ((System.Drawing.FontStyle)((System.Drawing.FontStyle.Bold | System.Drawing.FontStyle.Underline))));
            this.SourcesTab.Location = new System.Drawing.Point(7, 4);
            this.SourcesTab.Name = "SourcesTab";
            this.SourcesTab.Size = new System.Drawing.Size(405, 32);
            this.SourcesTab.TabIndex = 179;
            this.SourcesTab.Text = "Sources";
            this.SourcesTab.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
            // 
            // NumSourceTB
            // 
            this.NumSourceTB.Enabled = false;
            this.NumSourceTB.Location = new System.Drawing.Point(169, 107);
            this.NumSourceTB.Name = "NumSourceTB";
            this.NumSourceTB.ReadOnly = true;
            this.NumSourceTB.Size = new System.Drawing.Size(120, 20);
            this.NumSourceTB.TabIndex = 163;
            // 
            // NumSourceLab
            // 
            this.NumSourceLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.NumSourceLab.ForeColor = System.Drawing.SystemColors.GrayText;
            this.NumSourceLab.Location = new System.Drawing.Point(21, 106);
            this.NumSourceLab.Name = "NumSourceLab";
            this.NumSourceLab.Size = new System.Drawing.Size(142, 20);
            this.NumSourceLab.TabIndex = 162;
            this.NumSourceLab.Text = "Number of Sources:";
            this.NumSourceLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // shapeContainer4
            // 
            this.shapeContainer4.Location = new System.Drawing.Point(3, 3);
            this.shapeContainer4.Margin = new System.Windows.Forms.Padding(0);
            this.shapeContainer4.Name = "shapeContainer4";
            this.shapeContainer4.Shapes.AddRange(new Microsoft.VisualBasic.PowerPacks.Shape[] {
            this.lineShape5});
            this.shapeContainer4.Size = new System.Drawing.Size(1021, 249);
            this.shapeContainer4.TabIndex = 181;
            this.shapeContainer4.TabStop = false;
            // 
            // lineShape5
            // 
            this.lineShape5.BorderColor = System.Drawing.SystemColors.ControlDarkDark;
            this.lineShape5.Name = "lineShape5";
            this.lineShape5.X1 = 428;
            this.lineShape5.X2 = 428;
            this.lineShape5.Y1 = 11;
            this.lineShape5.Y2 = 210;
            // 
            // Outputs
            // 
            this.Outputs.BackColor = System.Drawing.SystemColors.Control;
            this.Outputs.Controls.Add(this.RunLengthTB);
            this.Outputs.Controls.Add(this.RunLengthLab);
            this.Outputs.Controls.Add(this.OutputNameTB);
            this.Outputs.Controls.Add(this.OutputNameLab);
            this.Outputs.Controls.Add(this.SaveFreqTB);
            this.Outputs.Controls.Add(this.SaveFreqLab);
            this.Outputs.Location = new System.Drawing.Point(4, 22);
            this.Outputs.Name = "Outputs";
            this.Outputs.Size = new System.Drawing.Size(1027, 255);
            this.Outputs.TabIndex = 14;
            this.Outputs.Text = "Outputs";
            // 
            // RunLengthTB
            // 
            this.RunLengthTB.Location = new System.Drawing.Point(163, 112);
            this.RunLengthTB.Name = "RunLengthTB";
            this.RunLengthTB.Size = new System.Drawing.Size(120, 20);
            this.RunLengthTB.TabIndex = 184;
            this.RunLengthTB.Text = "1095000";
            // 
            // RunLengthLab
            // 
            this.RunLengthLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.RunLengthLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.RunLengthLab.Location = new System.Drawing.Point(33, 111);
            this.RunLengthLab.Name = "RunLengthLab";
            this.RunLengthLab.Size = new System.Drawing.Size(124, 20);
            this.RunLengthLab.TabIndex = 183;
            this.RunLengthLab.Text = "Run Length (Days):";
            this.RunLengthLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // OutputNameTB
            // 
            this.OutputNameTB.Location = new System.Drawing.Point(163, 39);
            this.OutputNameTB.Name = "OutputNameTB";
            this.OutputNameTB.Size = new System.Drawing.Size(120, 20);
            this.OutputNameTB.TabIndex = 182;
            this.OutputNameTB.Text = "CEM";
            // 
            // OutputNameLab
            // 
            this.OutputNameLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.OutputNameLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.OutputNameLab.Location = new System.Drawing.Point(53, 38);
            this.OutputNameLab.Name = "OutputNameLab";
            this.OutputNameLab.Size = new System.Drawing.Size(104, 20);
            this.OutputNameLab.TabIndex = 181;
            this.OutputNameLab.Text = "File Name:";
            this.OutputNameLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // SaveFreqTB
            // 
            this.SaveFreqTB.Location = new System.Drawing.Point(163, 76);
            this.SaveFreqTB.Name = "SaveFreqTB";
            this.SaveFreqTB.Size = new System.Drawing.Size(120, 20);
            this.SaveFreqTB.TabIndex = 180;
            this.SaveFreqTB.Text = "3650";
            // 
            // SaveFreqLab
            // 
            this.SaveFreqLab.Font = new System.Drawing.Font("Microsoft Sans Serif", 8.25F, System.Drawing.FontStyle.Bold, System.Drawing.GraphicsUnit.Point, ((byte)(0)));
            this.SaveFreqLab.ForeColor = System.Drawing.SystemColors.ActiveCaptionText;
            this.SaveFreqLab.Location = new System.Drawing.Point(53, 75);
            this.SaveFreqLab.Name = "SaveFreqLab";
            this.SaveFreqLab.Size = new System.Drawing.Size(104, 20);
            this.SaveFreqLab.TabIndex = 179;
            this.SaveFreqLab.Text = "Save Frequency:";
            this.SaveFreqLab.TextAlign = System.Drawing.ContentAlignment.MiddleRight;
            // 
            // CoordTT
            // 
            this.CoordTT.AutoPopDelay = 5000;
            this.CoordTT.BackColor = System.Drawing.SystemColors.InactiveBorder;
            this.CoordTT.InitialDelay = 500;
            this.CoordTT.ReshowDelay = 100;
            this.CoordTT.ShowAlways = true;
            // 
            // SeeTabsButton
            // 
            this.SeeTabsButton.Anchor = ((System.Windows.Forms.AnchorStyles)((System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left)));
            this.SeeTabsButton.Location = new System.Drawing.Point(447, 291);
            this.SeeTabsButton.Name = "SeeTabsButton";
            this.SeeTabsButton.Size = new System.Drawing.Size(86, 24);
            this.SeeTabsButton.TabIndex = 178;
            this.SeeTabsButton.Text = "See Tabs";
            this.SeeTabsButton.Visible = false;
            this.SeeTabsButton.Click += new System.EventHandler(this.SeeTabsButton_Click);
            // 
            // zoomPanImageBox1
            // 
            this.zoomPanImageBox1.AutoScroll = true;
            this.zoomPanImageBox1.Image = null;
            this.zoomPanImageBox1.Location = new System.Drawing.Point(8, 34);
            this.zoomPanImageBox1.Name = "zoomPanImageBox1";
            this.zoomPanImageBox1.Size = new System.Drawing.Size(855, 212);
            this.zoomPanImageBox1.TabIndex = 148;
            this.zoomPanImageBox1.Visible = false;
            this.zoomPanImageBox1.Load += new System.EventHandler(this.zoomPanImageBox1_Load);
            // 
            // Form1
            // 
            this.AutoScaleBaseSize = new System.Drawing.Size(5, 13);
            this.AutoScroll = true;
            this.BackColor = System.Drawing.SystemColors.Control;
            this.ClientSize = new System.Drawing.Size(1088, 362);
            this.Controls.Add(this.SeeTabsButton);
            this.Controls.Add(this.pauseButton);
            this.Controls.Add(this.quitSaveButton);
            this.Controls.Add(this.startButton);
            this.Controls.Add(this.loadDataButton);
            this.Controls.Add(this.resumeButton);
            this.Controls.Add(this.MainWindowTabs);
            this.Controls.Add(this.statusBar1);
            this.Controls.Add(this.zoomPanImageBox1);
            this.Controls.Add(this.UpdateGraphPanel);
            this.Controls.Add(this.ZoomSlider);
            this.Controls.Add(this.ViewTabsCheck);
            this.Controls.Add(this.Graphic_ContrastSlider);
            this.Menu = this.mainMenu1;
            this.MinimumSize = new System.Drawing.Size(920, 400);
            this.Name = "Form1";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "Coastline Evolution Model (v.6)";
            this.Load += new System.EventHandler(this.Form1_Load);
            this.Shown += new System.EventHandler(this.Form1_Shown);
            this.Resize += new System.EventHandler(this.Form1_Resize);
            ((System.ComponentModel.ISupportInitialize)(this.InfoStatusPanel)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.IterationStatusPanel)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.TimeStatusPanel)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.QwStatusPanel)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.QsStatusPanel)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.waveAnglePanel)).EndInit();
            this.UpdateGraphPanel.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.trackBar1)).EndInit();
            this.Graphic_ContrastSlider.ResumeLayout(false);
            this.Graphic_ContrastSlider.PerformLayout();
            this.ZoomSlider.ResumeLayout(false);
            this.ZoomSlider.PerformLayout();
            ((System.ComponentModel.ISupportInitialize)(this.trackBar2)).EndInit();
            this.DescriptionTab.ResumeLayout(false);
            this.DescriptionTab.PerformLayout();
            this.WaveTab.ResumeLayout(false);
            this.WaveTab.PerformLayout();
            this.DEMTab.ResumeLayout(false);
            this.DEMTab.PerformLayout();
            this.MainWindowTabs.ResumeLayout(false);
            this.TideTab.ResumeLayout(false);
            this.TideTab.PerformLayout();
            this.ErosionTab.ResumeLayout(false);
            this.ErosionTab.PerformLayout();
            this.SourceSinkTab.ResumeLayout(false);
            this.SourceSinkTab.PerformLayout();
            this.Outputs.ResumeLayout(false);
            this.Outputs.PerformLayout();
            this.ResumeLayout(false);
            this.PerformLayout();

        }               
        

        // Run when the 'Load' button is clicked
        private void loadDataButton_Click(object sender, System.EventArgs e)
        {
            // Check for errors
            List<string> errors = new List<string>();
            errors.Add("Some data is missing or invalid, please check:" + Environment.NewLine + Environment.NewLine);

            if ((string.IsNullOrWhiteSpace(this.ColumnTB.Text)) || (string.IsNullOrWhiteSpace(this.RowsTB.Text)))
            {
                errors.Add("     - DEM" + Environment.NewLine);
            }
            else if (CompDEMTick.Checked == true && ((Convert.ToDouble(ColumnTB.Text) < 50) || (Convert.ToDouble(RowsTB.Text) < 50)))
            {
                errors.Add("     - Minimum DEM size = 50 x 50" + Environment.NewLine);
            }
            if ((ManWavTick.Checked == true) && ((string.IsNullOrWhiteSpace(this.WAngleTB.Text)) || (string.IsNullOrWhiteSpace(this.WPeriodTB.Text)) || (string.IsNullOrWhiteSpace(this.WHeightTB.Text)))) 
            {
                errors.Add("     - Wave Data" + Environment.NewLine);
            }               
            else if ((WaveFileTick.Checked == true) && ((string.IsNullOrWhiteSpace(this.WALoadTB.Text)) || (string.IsNullOrWhiteSpace(this.WPLoadTB.Text)) || (string.IsNullOrWhiteSpace(this.WHLoadTB.Text))))
            {
                errors.Add("     - Wave Data" + Environment.NewLine);
            }
            else if (ManWavTick.Checked == false && WaveFileTick.Checked == false && UA_WaveTick.Checked == false)
            {
                errors.Add("     - Wave Data" + Environment.NewLine);
            } 
            if (DoTidesTick.Checked == true && (string.IsNullOrWhiteSpace(this.LowTideTB.Text)))
            {
                errors.Add("     - Tide Data" + Environment.NewLine);
            }
            if ((string.IsNullOrWhiteSpace(this.ErosRateTB.Text)) || (string.IsNullOrWhiteSpace(this.PercentFastTB.Text)) || (string.IsNullOrWhiteSpace(this.PercentSlowTB.Text)) || (string.IsNullOrWhiteSpace(this.RockWeatherTB.Text)) || (string.IsNullOrWhiteSpace(this.SlowWeatherTB.Text)) || (string.IsNullOrWhiteSpace(this.FastWeatherTB.Text)))
            {
                errors.Add("     - Erosion and Weathering Rates" + Environment.NewLine);
            }
            if (SourceTick.Checked == true)
            {
                if ((ColSourceTick.Checked == true) && ((string.IsNullOrWhiteSpace(this.NumSourceTB.Text)) || (string.IsNullOrWhiteSpace(this.XSourceTB.Text))))
                {
                    errors.Add("     - Sediment Source(s)" + Environment.NewLine);
                }
                else if ((ColSourceTick.Checked == false) && ((string.IsNullOrWhiteSpace(this.NumSourceTB.Text)) || (string.IsNullOrWhiteSpace(this.XSourceTB.Text)) || (string.IsNullOrWhiteSpace(this.YSourceTB.Text))))
                {
                    errors.Add("     - Sediment Source(s)" + Environment.NewLine);
                }
            }
            if (SinkTick.Checked == true)
            {
                if ((ColSinkTick.Checked == true) && ((string.IsNullOrWhiteSpace(this.NumSinkTB.Text)) || (string.IsNullOrWhiteSpace(this.XSinkTB.Text))))
                {
                    errors.Add("     - Sediment Sink(s)" + Environment.NewLine);
                }
                else if ((ColSinkTick.Checked == false) && ((string.IsNullOrWhiteSpace(this.NumSinkTB.Text)) || (string.IsNullOrWhiteSpace(this.XSinkTB.Text)) || (string.IsNullOrWhiteSpace(this.YSinkTB.Text))))
                {
                    errors.Add("     - Sediment Sink(s)" + Environment.NewLine);
                }
            }
            if ((string.IsNullOrWhiteSpace(this.SaveFreqTB.Text)) || (string.IsNullOrWhiteSpace(this.OutputNameTB.Text)) || (string.IsNullOrWhiteSpace(this.RunLengthTB.Text)))
            {
                errors.Add("     - Outputs" + Environment.NewLine);
            }
            else if (string.IsNullOrWhiteSpace(this.RunLengthTB.Text))
            {
                errors.Add("     - Outputs" + Environment.NewLine);
            }
            else if (Convert.ToDouble(this.RunLengthTB.Text) % 1 != 0)
            {
                errors.Add("     - Run Length must be a whole number (Days)" + Environment.NewLine);
            }
            if(errors.Count > 1)
            {
                DialogResult Result = MessageBox.Show((string.Join(" ", errors.ToArray())), "Missing Data", MessageBoxButtons.OK, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button1, MessageBoxOptions.DefaultDesktopOnly);

                if (Result == DialogResult.OK)
                {
                    return;
                }
            }

            // Initialise Arrays, Variables and Graphics
            initialise();
            load_DEM();
            
            // Which items in the designer will be visible once the 'Load' button is clicked
            MainWindowTabs.Visible = false;
            ViewTabsCheck.Checked = false;
            zoomPanImageBox1.Visible = true;
            UpdateGraphPanel.Visible = true;
            loadDataButton.Enabled = false;
            Graphic_ContrastSlider.Visible = true;
            ZoomSlider.Visible = true;

            startButton.Visible = true;

            // Batch
            if (autorestart == 1 && Restart_count > 1)
            {
                startButton.PerformClick();
            }
        }               
        // Run when 'Start' button is clicked
        private void start_button_Click(object sender, System.EventArgs e)
        {
            quitSaveButton.Visible = false;
            loadDataButton.Visible = false;
            SeeTabsButton.Visible = false;
        }
        private void main_loop(object sender, System.EventArgs e)
        {

            int n;
            double tempflow=baseflow;
            double ince=cycle+60;

            gameClock = new Timer();

            pauseButton.Visible = true;
            resumeButton.Visible = true;
            quitSaveButton.Visible = true;
            SeeTabsButton.Visible = true;
            
            cycle = 0;
            time_1 = 1;
            time_factor = 60;           
            time_factor = 1;
            save_time = cycle;
            time_1 = cycle;

            // Creates the system drawing graphics
            mygraphics = this.CreateGraphics();

            this.InfoStatusPanel.Text="Starting main loop";         
            this.InfoStatusPanel.Text="Running";        
            
            // Here we go into the main loop,
            // not sure why its within a game clock thing, but I copied this bit of code to get
            // the event handler to work - and it seems OK so why change it.
            // so the main loop is really in erodedepo()
            
            for(n=1;n<=1;n++)
            {
                gameClock.Interval = 1;
                gameClock.Tick += new EventHandler(CEMmain);
                gameClock.Start();
            }            
        }

        //protected override void OnFormClosing(FormClosingEventArgs e)
        //{
        //    pauseButton_Click(pauseButton, EventArgs.Empty);

        //    endTime = DateTime.Now.TimeOfDay;
        //    speed = (endTime - startTime);
        //    DialogResult Result = MessageBox.Show(("Program at " + (counter - 1) + " days \nDo you want to exit? \n\nSpeed: " + speed.Hours + ":" + speed.Minutes + ":" + speed.Seconds + "(hh:mm:ss)"), " ", MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button1, MessageBoxOptions.DefaultDesktopOnly);

        //    if (Result == DialogResult.Yes)
        //    {
        //        //StreamWriter EndVol = new StreamWriter("OUTPUT_FILES/MorphChange/EndVol" + WaveFileTB.Text + ".out");
        //        //EndVol.Write("ncols " + ColumnTB.Text + Environment.NewLine + "nrows " + RowsTB.Text + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);

        //        //for (int yyyy = ymax - 1; yyyy >= 0; yyyy--)
        //        //{
        //        //    for (int xxxx = 0; xxxx < pbEnd; xxxx++)
        //        //    {
        //        //        EndVol.Write(Volume[xxxx, yyyy] + " ");
        //        //        TotalVolumeEnd += Volume[xxxx, yyyy];

        //        //        if (AboveWater[xxxx, yyyy] == 1)
        //        //        {
        //        //            TotalVolAboveEnd += Volume[xxxx, yyyy];
        //        //        }
        //        //    }
        //        //    EndVol.Write(Environment.NewLine);
        //        //}
        //        //EndVol.Write(Environment.NewLine + TotalVolumeEnd + ", " + TotalVolAboveEnd);

        //        //EndVol.Close();


        //        //StreamWriter XY_End = new StreamWriter("OUTPUT_FILES/MorphChange/XY_End_" + WaveFileTB.Text + ".out");

        //        //for (int Loop = 0; Loop < X.Length; Loop++)
        //        //{
        //        //    XY_End.Write(X[Loop] + ", " + Y[Loop] + Environment.NewLine);
        //        //}
        //        //XY_End.Close();

        //        Application.Exit();
        //    }
        //    else
        //    {
        //        resumeButton_Click(resumeButton, EventArgs.Empty);
        //    }
        //}

        //private void Form1_FormClosing(object sender, FormClosingEventArgs e)
        //{
        //    pauseButton_Click(pauseButton, EventArgs.Empty);

        //    endTime = DateTime.Now.TimeOfDay;
        //    speed = (endTime - startTime);
        //    DialogResult Result = MessageBox.Show(("Program at " + (counter - 1) + " days \nDo you want to exit? \n\nSpeed: " + speed.Hours + ":" + speed.Minutes + ":" + speed.Seconds + "(hh:mm:ss)"), " ", MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button1, MessageBoxOptions.DefaultDesktopOnly);

        //    if (Result == DialogResult.Yes)
        //    {
        //        StreamWriter EndVol = new StreamWriter("OUTPUT_FILES/MorphChange/EndVol" + WaveFileTB.Text + ".out");
        //        EndVol.Write("ncols " + ColumnTB.Text + Environment.NewLine + "nrows " + RowsTB.Text + Environment.NewLine + "xllcorner 0" + Environment.NewLine + "yllcorner 0" + Environment.NewLine + "cellsize 100" + Environment.NewLine + "NODATA_value -9999" + Environment.NewLine);

        //        for (int yyyy = ymax - 1; yyyy >= 0; yyyy--)
        //        {
        //            for (int xxxx = 0; xxxx < pbEnd; xxxx++)
        //            {
        //                EndVol.Write(Volume[xxxx, yyyy] + " ");
        //                TotalVolumeEnd += Volume[xxxx, yyyy];

        //                if (AboveWater[xxxx, yyyy] == 1)
        //                {
        //                    TotalVolAboveEnd += Volume[xxxx, yyyy];
        //                }
        //            }
        //            EndVol.Write(Environment.NewLine);
        //        }
        //        EndVol.Write(Environment.NewLine + TotalVolumeEnd + ", " + TotalVolAboveEnd);

        //        EndVol.Close();


        //        StreamWriter XY_End = new StreamWriter("OUTPUT_FILES/MorphChange/XY_End_" + WaveFileTB.Text + ".out");

        //        for (int Loop = 0; Loop < X.Length; Loop++)
        //        {
        //            XY_End.Write(X[Loop] + ", " + Y[Loop] + Environment.NewLine);
        //        }
        //        XY_End.Close();

        //        e.Cancel = false;
        //    }
        //    else
        //    {
        //        resumeButton_Click(resumeButton, EventArgs.Empty);
        //    }
        //}

        void RedrawCoastline()
        {
            //int i;
            //int repeat = 1;
            
            //int repeat2 = 1;
            //double celldifference = 0;
            //int a = 1;

            //for (i = 0; i <= TotalBeachCells; i++)
            //{
            //    //repeat = 1;
            //    //// Acreting
            //    //while (repeat == 1)
            //    //{
            //        if (TElevationDomain[X[i], Y[i]] >= maxDomainDepth + WaterLevel + WetDryThreshold)
            //        {
            //            AboveWater[X[i], Y[i]] = 1;
                        
            //            //while (repeat2 == 1)
            //            //{                        
            //                celldifference = (CellWidth * a) * Math.Tan((ShorefaceSlope * CellWidth) * (Math.PI / 180));

            //                if ((TElevationDomain[X[i], Y[i] + (a - 1)] >= maxDomainDepth + WaterLevel + (WetDryThreshold * WetDryThreshold)))
            //                {
            //                    TElevationDomain[X[i], Y[i] + a] = (maxDomainDepth + WaterLevel + WetDryThreshold);
            //                    TElevationCS[X[i], Y[i] + a] = (DomainDepthCS[X[i], Y[i] + a] - TElevationDomain[X[i], Y[i] + a]);
            //                    Volume[X[i], Y[i] + a] = TElevationCS[X[i], Y[i] + a] * (CellWidth * CellWidth);
                                
            //                    AboveWater[X[i], Y[i] + a] = 1;

            //                    //repeat2 = 1;
            //                    //a++;

            //                    //if (a + Y[i] >= ymax)
            //                    //{
            //                    //    repeat2 = 0;
            //                    //}
            //                }
            //                //else
            //                //{
            //                //    repeat2 = 0;
            //                //}
            //            }

            //            //Y[i] = Y[i] + a;

            //            //a = 1;
            //            //repeat = 0;
                    
            //        else if (TElevationDomain[X[i], Y[i]] < maxDomainDepth + WaterLevel + WetDryThreshold)
            //        {
            //            if (TElevationDomain[X[i], Y[i]] >= maxDomainDepth + WaterLevel - WetDryThreshold)
            //            {
            //                AboveWater[X[i], Y[i]] = 1;                 // Still remains the coastline cell, it is still above the water, but not completely
            //                //repeat = 0;
            //            }
            //            else if (TElevationDomain[X[i], Y[i]] < maxDomainDepth + WaterLevel - WetDryThreshold)
            //            {
            //                AboveWater[X[i], Y[i]] = 0;
            //                TElevationCS[X[i], Y[i]] = 0;
            //                TElevationDomain[X[i], Y[i]] = DomainDepthCS[X[i], Y[i]];
            //                Volume[X[i], Y[i]] = 0;

            //                //Y[i] = Y[i] - 1;
            //                //repeat = 1;
            //            }
            //        }
            //    //}  
            //}
        }


        void PauseRun(int x, int y, int in_)
        {
            // Pauses run until the 'q' key is pressed  
            // Can Print or Plot Out Useful info

            //MessageBox.Show("Paused");

            if (SaveLine == 1)
            {
                SaveLineToFile();
            }
            if (SaveFile == 1 || SaveFile == 2)
            {
                SaveSandToFile();
            }

            if (NoPauseRun == 1)
            {
                return;
            }

            //MessageBox.Show("End Pause");
        }




         /*.................................................................................................................*/




        //Graphics        
        void drawwater(System.Drawing.Graphics graphics)
        {
            Graphics objGraphics;
            objGraphics = Graphics.FromImage(m_objDrawingSurface);
            objGraphics.Clear(SystemColors.Control);

            int x, y;
            int t = 0;
            
            int redcol = 0, greencol = 0, bluecol = 0;
            int alphacol = 255;         
            
            double zDEM;
            double zCalc;               // Value to help identify min, max elevation values            
            double zMin = 0.0;
            double zMax = 10.0;
            double zRange;
  
            double hueMin;
            double hueMax;
            double satMin;
            double satMax;
            double valMin;
            double valMax;

            //Elevation
            double zElevRange;

            //Depth
            double zDepthRange;

            // Set Graphics Display Size
            if (xmax <= 0) xmax = 1;

            //set scaling of graphics - so X bmp pixels to every model pixel.
            t = graphics_scale;
            

            //// Colour PercentFullSand
            //if (menuItemGraphicsSand.Checked == true)
            //{
            //    int b = -1;
            //    int alpha;
            //    for (y = ymax - 1; y >= 0; y--)
            //    {
            //        b++;

            //        for (x = 0; x < pbEnd; x++)
            //        {
            //            if (PercentFullSand[x, y] > 0.0)
            //            {
            //                alpha = 255;

            //                SolidBrush brush = new SolidBrush(Color.FromArgb(alpha, 255, 0, 0));
            //                objGraphics.FillRectangle(brush, (x * t), ((b - 1) * t), t, t);
            //            }
            //        }
            //    }
            //}

            //// Colour Elevation
            //if (menuItemGraphicsSand.Checked == true)
            //{
            //    int ex, wy;
            //    int la = -1;
            //    int alpha = 255;

            //    for (wy = ymax - 1; wy >= 0; wy--)
            //    {
            //        la++;

            //        for (ex = 0; ex < pbEnd; ex++)
            //        {
            //            if (TElevationDomain[ex, wy] > WaterLevel + maxDomainDepth + WDThreshold)
            //            //if(AboveWater[ex, wy] > 0)
            //            {
            //                SolidBrush brush = new SolidBrush(Color.FromArgb(alpha, 255, 255, 0));
            //                objGraphics.FillRectangle(brush, (ex * t), ((la - 1) * t), t, t);
            //            }
            //           else
            //           {
            //                SolidBrush brush = new SolidBrush(Color.FromArgb(alpha, Color.AliceBlue));
            //                objGraphics.FillRectangle(brush, (ex * t), ((la - 1) * t), t, t);
            //           }
            //        }
            //    }
            //}

            //int exs, wys;
            //int las = -1;
            //for (wys = ymax - 1; wys >= 0; wys--)
            //{
            //    las++;

            //    for (exs = 0; exs < pbEnd; exs++)
            //    {
            //        if (DepthShelfMaterial[exs, wys] != DepthShelf[exs, wys] && Elevation[exs, wys] > 0)
            //        {
            //            SolidBrush brush = new SolidBrush(Color.Red);
            //            objGraphics.FillRectangle(brush, (exs * t), ((las - 1) * t), t, t);
            //        }
            //    }
            //}

            // Colour Depth       
            if (menuItemGraphicDepth.Checked == true)
            {
                int b = -1;
                hueMin = 225.0;
                hueMax = 225.0;
                satMin = 0.00;
                satMax = 0.95;
                valMin = 1.00;
                valMax = 1.00;
                
                //First find max, mis and range of DEM
                if (counter == 0)
                {
                    for (y = ymax - 1; y >= 0; y--)
                    {
                        for (x = 0; x < pbEnd; x++)
                        {
                            zCalc = (WaterLevel + maxDomainDepth) - TElevationDomain[x, y];

                            if (zCalc != -9999)
                            {
                                if (zCalc < zDepthvMin)
                                {
                                    zDepthvMin = zCalc;
                                }
                                if (zCalc > zDepthMax)
                                {
                                    zDepthMax = zCalc;
                                }
                            }
                        }
                    }
                }
                zDepthRange = zDepthMax - zDepthvMin;

                for (y = ymax - 1; y >= 0; y--)
                {
                    b++;

                    for (x = 0; x < pbEnd; x++)
                    {
                        zDEM = (WaterLevel + maxDomainDepth) - TElevationDomain[x, y];

                        // Hue
                        hue = hueMax - (((zDEM - zDepthvMin) / (zDepthRange)) * (hueMax - hueMin));
                        // Saturdation
                        sat = (((zDEM - zDepthvMin) / (zDepthRange)) * (satMax - satMin)) + satMin;
                        // Value
                        val = (((zDEM - zDepthvMin) / (zDepthRange)) * (valMax - valMin)) + valMin;
                        
                        if (double.IsInfinity(hue))
                        {
                        }

                        Color_HSVtoRGB();
                        redcol = System.Convert.ToInt32(red * 255);
                        greencol = System.Convert.ToInt32(green * 255);
                        bluecol = System.Convert.ToInt32(blue * 255);
                        alphacol = 50;

                        if (AboveWater[x, y] == 0)
                        {
                            SolidBrush brush = new SolidBrush(Color.FromArgb(alphacol, redcol, greencol, bluecol));
                            objGraphics.FillRectangle(brush, (x * t), ((b - 1) * t), t, t);
                        }
                    }
                }
            }

            // Colour Elevation
            if (menuItemGraphicVolume.Checked == true)
            {
                int b = -1;
                ////Yellow
                //hueMin = 58.0;
                //hueMax = 59.0;
                //satMin = 0.20;
                //satMax = 0.95;
                //valMin = 1.00;
                //valMax = 1.00;

                //Grey
                hueMin = 0.00;
                hueMax = 0.00;
                satMin = 0.00;
                satMax = 0.00;
                valMin = 0.40;
                valMax = 0.50;
                

                //First find max, mis and range of DEM  
                if (counter == 0)
                {
                    for (y = ymax - 1; y >= 0; y--)
                    {
                        for (x = 0; x < pbEnd; x++)
                        {
                            zCalc = TElevationDomain[x, y] - (WaterLevel + maxDomainDepth);

                            if (zCalc != -9999 && zCalc > 0)
                            {
                                if (zCalc < zElevMin)
                                {
                                    zElevMin = zCalc;
                                }
                                if (zCalc > zElevMax)
                                {
                                    zElevMax = zCalc;
                                }
                            }
                        }
                    }
                }
                
                zElevRange = zElevMax - zElevMin;

                for (y = ymax - 1; y >= 0; y--)
                {
                    b++;

                    for (x = 0; x < pbEnd; x++)
                    {
                        zDEM = TElevationDomain[x, y] - (WaterLevel + maxDomainDepth);

                        // Hue
                        hue = hueMax - (((zDEM - zElevMin) / (zElevRange)) * (hueMax - hueMin));

                        if (double.IsInfinity(hue))
                        {
                        }
                        // Saturdation
                        sat = (((zDEM - zElevMin) / (zElevRange)) * (satMax - satMin)) + satMin;
                        // Value
                        val = (((zDEM - zElevMin) / (zElevRange)) * (valMax - valMin)) + valMin;

                        Color_HSVtoRGB();
                        redcol = System.Convert.ToInt32(red * 255);
                        greencol = System.Convert.ToInt32(green * 255);
                        bluecol = System.Convert.ToInt32(blue * 255);
                        alphacol = 100;

                        //if (zDEM == 0.0)
                        //{
                        //    SolidBrush brush = new SolidBrush(Color.FromArgb(50,Color.AliceBlue));
                        //    objGraphics.FillRectangle(brush, (x * t), ((b - 1) * t), t, t);
                        //}
                        if (AboveWater[x, y] == 1)
                        {
                            //SolidBrush brush = new SolidBrush(Color.FromArgb(alphacol, redcol, greencol, bluecol));
                            SolidBrush brush = new SolidBrush(Color.Gray);
                            objGraphics.FillRectangle(brush, (x * t), ((b - 1) * t), t, t);
                        }
                        //else
                        //{
                        //    SolidBrush brush = new SolidBrush(Color.FromArgb(50, Color.AliceBlue));
                        //    objGraphics.FillRectangle(brush, (x * t), ((b - 1) * t), t, t);
                        //}
                    }
                }
            }

            ////// Colour PercentFullRock
            ////if (menuItemGraphicsRock.Checked == true)
            ////{
            ////    int a = -1;
            ////    for (y = ymax - 1; y >= 0; y--)
            ////    {
            ////        a++;

            ////        for (x = 0; x < pbEnd; x++)
            ////        {
            ////            if (PercentFullRock[x, y] > 0.0)
            ////            {
            ////                SolidBrush brush = new SolidBrush(Color.SaddleBrown);
            ////                objGraphics.FillRectangle(brush, (x * t), ((a - 1) * t), t, t);
            ////            }
            ////        }
            ////    }
            ////}

            ////// Colour AboveTideOLD = FALSE
            ////int c = -1;
            ////for (y = ymax - 1; y >= 0; y--)
            ////{
            ////    c++;

            ////    //for (x = xDisplayStart; x < xDisplayEnd; x++)
            ////    for (x = 0; x < pbEnd; x++)
            ////    {
            ////        // PercentFull Sand
            ////        if (AboveTideOLD[x, y] == false)
            ////        {
            ////            SolidBrush semiTransBrush = new SolidBrush(Color.FromArgb(50, 100, 149, 237));
            ////            //SolidBrush semiTransBrush = new SolidBrush(Color.Turquoise);
            ////            objGraphics.FillRectangle(semiTransBrush, ((x /*- xDisplayStart*/) * t), ((c - 1) * t), t, t);
            ////        }
            ////    }
            ////}

            // Colour the X[] Y[] array (beach/tide mark)
            if (menuItemGraphicsXY.Checked == true)
            {
                int d = 0;
                int e = 0;
                int f;
                int g;
                while (X[d] > -1 && Y[d] > -1 && d < (X.Length - 1))
                {
                    f = X[d];
                    g = Y[e];

                    SolidBrush brush = new SolidBrush(Color.Blue);
                    objGraphics.FillRectangle(brush, (f * t), (((ymax - 2) - g) * t), t, t);
                    
                    //if (InShadow[d] == 'y')
                    //{
                    //    SolidBrush brush_red = new SolidBrush(Color.Red);
                    //    objGraphics.FillRectangle(brush_red, (f * t), (((ymax - 2) - g) * t), t, t);
                    //}

                    d++;
                    e++;
                }
            }

            // Initial XY
            if (menuItemGraphicInitialXY.Checked == true)
            {
                int d = 0;
                int e = 0;
                int f;
                int g;
                while (initialX[d] > -1 && initialY[d] > -1 && d < (initialX.Length - 1))
                {
                    f = initialX[d];
                    g = initialY[e];

                    SolidBrush brush = new SolidBrush(Color.DarkBlue);   
                    objGraphics.FillRectangle(brush, (f * t), (((ymax - 2) - g) * t), t, t);

                    d++;
                    e++;
                } 
            }

            // Shadow
            if (menuItemShadow.Checked == true)
            {
                this.waveAnglePanel.Text = Convert.ToString(WaveAngle * radtodeg);

                int bb = -1;

                for (int yy = ymax - 1; yy >= 0; yy--)
                {
                    bb++;
                    for (int xx = 0; xx < pbEnd; xx++)
                    {
                        if (InShadow_domain[xx, yy] == 1 && AboveWater[xx, yy] == 0)
                        {
                            SolidBrush brush = new SolidBrush(Color.Orange);
                            objGraphics.FillRectangle(brush, (xx * t), ((bb - 1) * t), t, t);
                        }
                    }
                }
            }


            // RED / GREEN for +- material > 2m 
            if (menuItemGraphicsRock.Checked == true)
            { 
                int bb = -1;

                for (int yy = ymax - 1; yy >= 0; yy--)
                {
                    bb++;
                    for (int xx = 0; xx < pbEnd; xx++)
                    {
                        //if (((PreviousVolume[xx, yy] - Volume[xx, yy]) / (CellWidth * CellWidth)) < -0)
                        //{
                        //    SolidBrush brush = new SolidBrush(Color.Green);
                        //    objGraphics.FillRectangle(brush, (xx * t), ((bb - 1) * t), t, t);

                        //    //// Qw Status panel
                        //    //this.QwStatusPanel.Text = xx + "," + yy + " : " + ((PreviousVolume[xx, yy] - Volume[xx, yy]) / (CellWidth * CellWidth));
                        //}
                        //else if (((PreviousVolume[xx, yy] - Volume[xx, yy]) / (CellWidth * CellWidth)) > 0)
                        //{
                        //    SolidBrush brush = new SolidBrush(Color.Red);
                        //    objGraphics.FillRectangle(brush, (xx * t), ((bb - 1) * t), t, t);

                        //    //// Qs Status panel
                        //    //this.QsStatusPanel.Text = xx + "," + yy + " : " + ((PreviousVolume[xx, yy] - Volume[xx, yy]) / (CellWidth * CellWidth));
                        //}
                        if (Linear_Shoreline[xx, yy] == 1)
                        {
                            SolidBrush brush = new SolidBrush(Color.Green);
                            objGraphics.FillRectangle(brush, (xx * t), ((bb - 1) * t), t, t);
                        }
                        //else if (AboveWater[xx, yy] == 1)
                        //{
                        //    SolidBrush brush = new SolidBrush(Color.LightGray);
                        //    objGraphics.FillRectangle(brush, (xx * t), ((bb - 1) * t), t, t);
                        //}

                        //if ((((PreviousVolume[xx, yy] - Volume[xx, yy]) / (CellWidth * CellWidth)) < -0) && AboveWater[xx, yy] == 1)
                        //{
                        //    SolidBrush brush = new SolidBrush(Color.Green);
                        //    objGraphics.FillRectangle(brush, (xx * t), ((bb - 1) * t), t, t);

                        //    // Qw Status panel
                        //    this.QwStatusPanel.Text = xx + "," + yy + " : " + ((PreviousVolume[xx, yy] - Volume[xx, yy]) / (CellWidth * CellWidth));
                        //}
                        //else if ((((PreviousVolume[xx, yy] - Volume[xx, yy]) / (CellWidth * CellWidth)) > 0) && AboveWater[xx, yy] == 1)
                        //{
                        //    SolidBrush brush = new SolidBrush(Color.Red);
                        //    objGraphics.FillRectangle(brush, (xx * t), ((bb - 1) * t), t, t);

                        //    // Qs Status panel
                        //    this.QsStatusPanel.Text = xx + "," + yy + " : " + ((PreviousVolume[xx, yy] - Volume[xx, yy]) / (CellWidth * CellWidth));
                        //}
                        //else
                        //{
                        //    SolidBrush brush = new SolidBrush(Color.LightGray);
                        //    objGraphics.FillRectangle(brush, (xx * t), ((bb - 1) * t), t, t);
                        //}
                    }
                }
            }
           

            
            string drawString1 = "0";
            string drawString2 = Convert.ToString(xDisplayStart);
            string drawString3 = Convert.ToString(xmax);
            string drawString4 = Convert.ToString(xDisplayEnd);
            string drawString5 = Convert.ToString(pbEnd);
            string drawString6 = Convert.ToString(ymax/2);
            string drawString7 = Convert.ToString(ymax);

            Font drawFont = new Font("Arial", 5);
            SolidBrush TextBrush = new SolidBrush(Color.Black);            
            
            objGraphics.DrawString(drawString1, drawFont, TextBrush, (0 * t), ((ymax-2) * t));
            objGraphics.DrawString(drawString2, drawFont, TextBrush, (xDisplayStart * t), ((ymax - 2) * t));
            objGraphics.DrawString(drawString3, drawFont, TextBrush, (xmax * t), ((ymax - 2) * t));
            objGraphics.DrawString(drawString4, drawFont, TextBrush, (xDisplayEnd * t), ((ymax - 2) * t));
            objGraphics.DrawString(drawString5, drawFont, TextBrush, ((pbEnd-(drawString5.Length)) * t), ((ymax - 2) * t));
            objGraphics.DrawString(drawString6, drawFont, TextBrush, (0 * t), ((ymax / 2) * t));
            objGraphics.DrawString(drawString7, drawFont, TextBrush, (0 * t), ((0) * t));

            drawFont.Dispose();
            TextBrush.Dispose();   
            
            objGraphics.Dispose();
            zoomPanImageBox1.Image = m_objDrawingSurface;      
        }
        void Color_HSVtoRGB()
        {
            // Convert HSV to RGB.

            if (sat == 0)
            {
                // If sat is 0, all colors are the same - this is some flavor of gray.
                red = val;
                green = val;
                blue = val;
            }
            else
            {
                double pFactor;
                double qFactor;
                double tFactor;

                double fractionalSector;
                int sectorNumber;
                double sectorPos;

                // The color wheel consists of six 60 degree sectors
                // Figure out which sector you are in.
                sectorPos = hue / 60;

                sectorNumber = (int)(Math.Floor(sectorPos));

                // get the fractional part of the sector.
                // That is, how many degrees into the sector are you?
                fractionalSector = sectorPos - sectorNumber;

                // Calculate values for the three axes of the color. 
                pFactor = val * (1 - sat);
                qFactor = val * (1 - (sat * fractionalSector));
                tFactor = val * (1 - (sat * (1 - fractionalSector)));

                // Assign the fractional colors to r, g, and b based on the sector the angle is in.
                switch (sectorNumber)
                {
                    case 0:
                        red = val;
                        green = tFactor;
                        blue = pFactor;
                        break;
                    case 1:
                        red = qFactor;
                        green = val;
                        blue = pFactor;
                        break;
                    case 2:
                        red = pFactor;
                        green = val;
                        blue = tFactor;
                        break;
                    case 3:
                        red = pFactor;
                        green = qFactor;
                        blue = val;
                        break;
                    case 4:
                        red = tFactor;
                        green = pFactor;
                        blue = val;
                        break;
                    case 5:
                        red = val;
                        green = pFactor;
                        blue = qFactor;
                        break;
                }
            }
        }
        private void Form1_Resize(object sender, EventArgs e)
        {
           zoomPanImageBox1.Height = this.Height - 225;
           zoomPanImageBox1.Width = this.Width - 20;
        }        
        private void zoomPanImageBox1_Load(object sender, EventArgs e)
        {

        }
        private void statusBar1_PanelClick(object sender, System.Windows.Forms.StatusBarPanelClickEventArgs e)
        {
            // No action
        }      
        
        //File Tab
        private void menuItemFileOpen_Click(object sender, System.EventArgs e)
        {
            XmlTextReader xreader;          

            OpenFileDialog ConfigOpen = new OpenFileDialog();
            ConfigOpen.InitialDirectory = Directory.GetCurrentDirectory();
            ConfigOpen.Filter = "cfg files (*.xml)|*.xml|All files (*.*)|*.*";
            ConfigOpen.FilterIndex = 1;
            ConfigOpen.RestoreDirectory = false;

            if (ConfigOpen.ShowDialog() == DialogResult.OK)
            {
                ConfigName = ConfigOpen.FileName;

                xreader = new XmlTextReader(ConfigName);

                //Read the file
                if (xreader != null)                
                {
                    xreader.ReadStartElement("Parameters");
                    
                    // DEM
                    xreader.ReadStartElement("DigitalElevationModel");                                     
                    DEMTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("DEMTick"));
                    DEMTextBox.Text = xreader.ReadElementString("DEMTextBox");
                    CompDEMTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("CompDEMTick"));
                    NormTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("NormTick"));
                    WigglyTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("WigglyTick"));
                    BlockTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("BlockTick"));
                    ColumnTB.Text = xreader.ReadElementString("ColumnTB");
                    RowsTB.Text = xreader.ReadElementString("RowsTB");
                    xreader.ReadEndElement();

                    // Wave Climate
                    xreader.ReadStartElement("WaveClimate");
                    ManWavTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("ManWavTick"));
                    WaveFileTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("WaveFileTick"));
                    BinnedTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("BinnedTick"));
                    WAngleTB.Text = xreader.ReadElementString("WAngleTB");
                    WPeriodTB.Text = xreader.ReadElementString("WPeriodTB");
                    WHeightTB.Text = xreader.ReadElementString("WHeightTB");
                    WaveFileTB.Text = xreader.ReadElementString("WaveFileTB");
                    WALoadTB.Text = xreader.ReadElementString("WALoadTB");
                    WPLoadTB.Text = xreader.ReadElementString("WPLoadTB");
                    WHLoadTB.Text = xreader.ReadElementString("WHLoadTB");
                    xreader.ReadEndElement();

                    // Tides
                    xreader.ReadStartElement("Tides");                   
                    DoTidesTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("DoTidesTick"));
                    LowTideTB.Text = xreader.ReadElementString("WaterHeightTB");
                    HighTideTB.Text = xreader.ReadElementString("HighTideTB");
                    xreader.ReadEndElement();

                    // Erosion and Weathering
                    xreader.ReadStartElement("ErosionWeathering");
                    ErosRateTB.Text = xreader.ReadElementString("ErosRateTB");
                    PercentFastTB.Text = xreader.ReadElementString("PercentFastTB");
                    PercentSlowTB.Text = xreader.ReadElementString("PercentSlowTB");
                    RockWeatherTB.Text = xreader.ReadElementString("RockWeatherTB");
                    SlowWeatherTB.Text = xreader.ReadElementString("SlowWeatherTB");
                    FastWeatherTB.Text = xreader.ReadElementString("FastWeatherTB");
                    xreader.ReadEndElement();

                    // Sources and Sinks
                    xreader.ReadStartElement("SourcesSinks");                    
                    SourceTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("SourceTick"));
                    ColSourceTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("ColSourceTick"));
                    NumSourceTB.Text = xreader.ReadElementString("NumSourceTB");
                    XSourceTB.Text = xreader.ReadElementString("XSourceTB");
                    YSourceTB.Text = xreader.ReadElementString("YSourceTB");
                    SinkTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("SinkTick"));
                    ColSinkTick.Checked = XmlConvert.ToBoolean(xreader.ReadElementString("ColSinkTick"));
                    NumSinkTB.Text = xreader.ReadElementString("NumSinkTB");
                    SinkinessTB.Text = xreader.ReadElementString("SinkinessTB");
                    XSinkTB.Text = xreader.ReadElementString("XSinkTB");
                    YSinkTB.Text = xreader.ReadElementString("YSinkTB");
                    xreader.ReadEndElement();

                    // Outputs
                    xreader.ReadStartElement("OutputsTab");
                    OutputNameTB.Text = xreader.ReadElementString("OutputNameTB");
                    SaveFreqTB.Text = xreader.ReadElementString("SaveFreqTB");
                    RunLengthTB.Text = xreader.ReadElementString("RunLengthTB");
                    xreader.ReadEndElement();
                    
                    // Description
                    xreader.ReadStartElement("DescripTB");
                    DescripTB.Text = xreader.ReadElementString("DescripTB");                   
                    xreader.ReadEndElement();

                    xreader.Close();
                    
                    this.Text = basetext + " (" + Path.GetFileName(ConfigName) + ")";
                    loadDataButton.Enabled = true;
                    startButton.Enabled = false;                
                }
            }       
        }       
        private void menuItemFileSave_Click(object sender, System.EventArgs e)
        {
            XmlTextWriter xwriter;

            if ((sender == menuItemFileSaveAs) || (ConfigName == null))
            {               
                SaveFileDialog saveAsConfig = new SaveFileDialog();

                saveAsConfig.InitialDirectory = Directory.GetCurrentDirectory();
                saveAsConfig.Filter = "cfg files (*.xml)|*.xml|All files (*.*)|*.*";
                saveAsConfig.FilterIndex = 1;
                saveAsConfig.RestoreDirectory = false;

                if (saveAsConfig.ShowDialog() == DialogResult.OK)
                {
                    ConfigName = saveAsConfig.FileName;
                }
            }

            if (ConfigName != null)
            {

                //Create a new XmlTextWriter.
                xwriter = new XmlTextWriter(ConfigName, System.Text.Encoding.UTF8);

                //Write the beginning of the document including the document declaration. Standalone is true. 
                //Use indentation for readability.
                xwriter.Formatting = Formatting.Indented;
                xwriter.Indentation = 4;

                xwriter.WriteStartDocument(true);

                //Write the beginning of the "data" element. This is the opening tag to our data 
                xwriter.WriteStartElement("Parameters");
                
                // DEM                  
                xwriter.WriteStartElement("DigitalElevationModel");                   
                xwriter.WriteElementString("DEMTick", XmlConvert.ToString(DEMTick.Checked));
                xwriter.WriteElementString("DEMTextBox", DEMTextBox.Text);                      
                xwriter.WriteElementString("CompDEMTick", XmlConvert.ToString(CompDEMTick.Checked));            
                xwriter.WriteElementString("NormTick", XmlConvert.ToString(NormTick.Checked));          
                xwriter.WriteElementString("WigglyTick", XmlConvert.ToString(WigglyTick.Checked));          
                xwriter.WriteElementString("BlockTick", XmlConvert.ToString(BlockTick.Checked));                  
                xwriter.WriteElementString("ColumnTB", ColumnTB.Text);              
                xwriter.WriteElementString("RowsTB", RowsTB.Text);
                xwriter.WriteEndElement();

                // Wave Climate
                xwriter.WriteStartElement("WaveClimate");                  
                xwriter.WriteElementString("ManWavTick", XmlConvert.ToString(ManWavTick.Checked));
                xwriter.WriteElementString("WaveFileTick", XmlConvert.ToString(WaveFileTick.Checked));
                xwriter.WriteElementString("BinnedTick", XmlConvert.ToString(BinnedTick.Checked));
                xwriter.WriteElementString("WAngleTB", WAngleTB.Text);
                xwriter.WriteElementString("WPeriodTB", WPeriodTB.Text);
                xwriter.WriteElementString("WHeightTB", WHeightTB.Text);
                xwriter.WriteElementString("WaveFileTB", WaveFileTB.Text);
                xwriter.WriteElementString("WALoadTB", WALoadTB.Text);
                xwriter.WriteElementString("WPLoadTB", WPLoadTB.Text);
                xwriter.WriteElementString("WHLoadTB", WHLoadTB.Text);
                xwriter.WriteEndElement();
           
                // Tides
                xwriter.WriteStartElement("Tides");                         
                xwriter.WriteElementString("DoTidesTick", XmlConvert.ToString(DoTidesTick.Checked));  
                xwriter.WriteElementString("WaterHeightTB", LowTideTB.Text);
                xwriter.WriteElementString("HighTideTB", HighTideTB.Text);
                xwriter.WriteEndElement();

                // Erosion and Weathering
                xwriter.WriteStartElement("ErosionWeathering");
                xwriter.WriteElementString("ErosRateTB", ErosRateTB.Text);
                xwriter.WriteElementString("PercentFastTB", PercentFastTB.Text);
                xwriter.WriteElementString("PercentSlowTB", PercentSlowTB.Text);
                xwriter.WriteElementString("RockWeatherTB", RockWeatherTB.Text);
                xwriter.WriteElementString("SlowWeatherTB", SlowWeatherTB.Text);
                xwriter.WriteElementString("FastWeatherTB", FastWeatherTB.Text);
                xwriter.WriteEndElement();

                // Sources and Sinks
                xwriter.WriteStartElement("SourcesSinks");                                      
                xwriter.WriteElementString("SourceTick", XmlConvert.ToString(SourceTick.Checked));                          
                xwriter.WriteElementString("ColSourceTick", XmlConvert.ToString(ColSourceTick.Checked));  
                xwriter.WriteElementString("NumSourceTB", NumSourceTB.Text);                
                xwriter.WriteElementString("XSourceTB", XSourceTB.Text);                
                xwriter.WriteElementString("YSourceTB", YSourceTB.Text);
                xwriter.WriteElementString("SinkTick", XmlConvert.ToString(SinkTick.Checked));                              
                xwriter.WriteElementString("ColSinkTick", XmlConvert.ToString(ColSinkTick.Checked)); 
                xwriter.WriteElementString("NumSinkTB", NumSinkTB.Text);
                xwriter.WriteElementString("SinkinessTB", SinkinessTB.Text);
                xwriter.WriteElementString("XSinkTB", XSinkTB.Text);
                xwriter.WriteElementString("YSinkTB", YSinkTB.Text);
                xwriter.WriteEndElement();

                // Outputs
                xwriter.WriteStartElement("OutputsTab");
                xwriter.WriteElementString("OutputNameTB", OutputNameTB.Text);
                xwriter.WriteElementString("SaveFreqTB", SaveFreqTB.Text);
                xwriter.WriteElementString("RunLengthTB", RunLengthTB.Text);
                xwriter.WriteEndElement(); 

                
                // Description
                xwriter.WriteStartElement("DescripTB");
                xwriter.WriteElementString("DescripTB", DescripTB.Text);
                xwriter.WriteEndElement();
                
                xwriter.WriteEndElement();

                //End the document
                xwriter.WriteEndDocument();

                //Flush the xml document to the underlying stream and
                //close the underlying stream. The data will not be
                //written out to the stream until either the Flush()
                //method is called or the Close() method is called.
                xwriter.Close();

                this.Text = basetext + " (" + Path.GetFileName(ConfigName) + ")";
            }
        }

        // Graphics Tab
        private void menuItemGraphicsRock_Click(object sender, EventArgs e)
        {
            if (menuItemGraphicsRock.Checked == true)
            {
                menuItemGraphicsRock.Checked = false;
            }
            else if (menuItemGraphicsRock.Checked == false)
            {
                menuItemGraphicsRock.Checked = true;
            } 
            
            updateClick = 1;
            this.Refresh();
            drawwater(mygraphics);
        }
        private void menuItemGraphicsSand_Click(object sender, EventArgs e)
        {
            if (menuItemGraphicsSand.Checked == true)
            {
                menuItemGraphicsSand.Checked = false;
            }
            else if (menuItemGraphicsSand.Checked == false)
            {
                menuItemGraphicsSand.Checked = true;
            }

            updateClick = 1;
            this.Refresh();
            drawwater(mygraphics);
        }
        private void menuItemGraphicsXY_Click(object sender, EventArgs e)
        {
            if (menuItemGraphicsXY.Checked == true)
            {
                menuItemGraphicsXY.Checked = false;
            }
            else if (menuItemGraphicsXY.Checked == false)
            {
                menuItemGraphicsXY.Checked = true;
            } 
            
            updateClick = 1;
            this.Refresh(); 
            drawwater(mygraphics);
        }
        private void menuItemGraphicDepth_Click(object sender, EventArgs e)
        {
            if (menuItemGraphicDepth.Checked == true)
            {
                menuItemGraphicDepth.Checked = false;
            }
            else if (menuItemGraphicDepth.Checked == false)
            {
                menuItemGraphicDepth.Checked = true;
            }

            updateClick = 1;
            this.Refresh();
            drawwater(mygraphics);
        }
        private void menuItemGraphicVolume_Click(object sender, EventArgs e)
        {
            if (menuItemGraphicVolume.Checked == true)
            {
                menuItemGraphicVolume.Checked = false;
            }
            else if (menuItemGraphicVolume.Checked == false)
            {
                menuItemGraphicVolume.Checked = true;
            }

            updateClick = 1;
            this.Refresh();
            drawwater(mygraphics);
        }
        private void menuItemGraphicInitialXY_Click(object sender, EventArgs e)
        {
            if (menuItemGraphicInitialXY.Checked == true)
            {
                menuItemGraphicInitialXY.Checked = false;
            }
            else if (menuItemGraphicInitialXY.Checked == false)
            {
                menuItemGraphicInitialXY.Checked = true;
            }

            updateClick = 1;
            this.Refresh();
            drawwater(mygraphics);
        }
        private void menuItemShadow_Click(object sender, EventArgs e)
        {
            if (menuItemShadow.Checked == true)
            {
                menuItemShadow.Checked = false;
            }
            else if (menuItemShadow.Checked == false)
            {
                menuItemShadow.Checked = true;
            }

            updateClick = 1;
            this.Refresh();
            drawwater(mygraphics);
        }

        // Scroll Bars
        private void trackBar1_Scroll(object sender, EventArgs e)
        {
            contrastMultiplier = contrastFactor[trackBar1.Value];
            drawwater(mygraphics);
        }
        private void trackBar2_Scroll(object sender, EventArgs e)
        {
            magnifyValue = zoomFactor[this.trackBar2.Value];
            zoomPanImageBox1.setZoom();
        }        
        private void comboBox1_SelectedValueChanged(object sender, EventArgs e)
        {
            updateClick = 1;
            this.Refresh();
            drawwater(mygraphics);
        }

        // Quick Buttons
        private void updateGraphics_Click_1(object sender, System.EventArgs e)
        {
            updateClick = 1;
            this.Refresh();
            drawwater(mygraphics);
        }       
        void quitSaveButton_Click(object sender, System.EventArgs e)
        {
            save_data(1,9999);            
            this.Close();           
        }       
        private void resumeButton_Click(object sender, EventArgs e)
        {
            gameClock.Start();
        }
        private void pauseButton_Click(object sender, EventArgs e)
        {
            this.updateGraphics_Click_1(updateGraphicsButton, EventArgs.Empty);
            this.QwStatusPanel.Text = Convert.ToString(WaveAngle);
            this.QsStatusPanel.Text = Convert.ToString(WaveAngle * (180.0 / Math.PI));
            gameClock.Stop();
        }
        private void SeeTabsButton_Click(object sender, EventArgs e)
        {
            if (this.MainWindowTabs.Visible == true)
            {
                MainWindowTabs.Visible = false;
                SeeTabsButton.Text = "See Tabs";
            }
            else if (this.MainWindowTabs.Visible == false)
            {
                MainWindowTabs.Visible = true;
                SeeTabsButton.Text = "Simulation";
            }
        }

        // DEM
        private void DEMFileExplorer_Click(object sender, EventArgs e)
        {
            string[] DEMLineArray = new string[3];
            string[] DEMLineArray2 = new string[2];
            int z;
            int xFromFile;
            int yFromFile;

            OpenFileDialog DEMFileName = new OpenFileDialog();
            DEMFileName.InitialDirectory = Directory.GetCurrentDirectory();

            if (DEMFileName.ShowDialog() == DialogResult.OK)
            {
                DEMFilePath = DEMFileName.FileName;
                DEMTextBox.Text = DEMFileName.SafeFileName;

                Stream fileStream = DEMFileName.OpenFile();
                StreamReader reader = new StreamReader(fileStream);

                for (z = 1; z <= 3; z++)
                {
                    DEMLineArray[z - 1] = reader.ReadLine();
                }

                // get xmax and ymax from input headers                               
                DEMLineArray2 = DEMLineArray[0].Split(new char[] { ' ' });  // Number of Columns
                int sp = 1;
                while (DEMLineArray[sp] == "")
                {
                    sp++;
                }
                xFromFile = int.Parse(DEMLineArray2[sp]);

                DEMLineArray2 = DEMLineArray[1].Split(new char[] { ' ' });  // Number of Rows
                sp = 1;
                while (DEMLineArray2[sp] == "")
                {
                    sp++;
                }
                yFromFile = (int.Parse(DEMLineArray2[sp]) / 3);

                ColumnTB.Text = Convert.ToString(xFromFile);
                RowsTB.Text = Convert.ToString(yFromFile);

                fileStream.Close();
            }
        }  
        private void DEMTick_CheckedChanged(object sender, EventArgs e)
        {
            if (DEMTick.Checked == true)
            {
                DEMTextBox.Enabled = true;
                DEMTextBox.ForeColor = Color.Black;
                DEMBrowseButton.Enabled = true;
                DEMBrowseButton.ForeColor = Color.Black;

                CompDEMTick.Checked = false;

                ColumnTB.ReadOnly = true;
                RowsTB.ReadOnly = true;
                ColLabel.ForeColor = Color.Black;
                RowLabel.ForeColor = Color.Black;

                if (string.IsNullOrWhiteSpace(this.DEMTextBox.Text))
                {
                    ColumnTB.Text = "";
                    RowsTB.Text = "";
                }
                else
                {
                    //Find x and y values for DEM in textbox
                    string[] DEMLineArray = new string[3];
                    string[] DEMLineArray2 = new string[2];
                    int z;

                    StreamReader reader = new StreamReader("INPUT_FILES/" + DEMTextBox.Text);

                    for (z = 1; z <= 3; z++)
                    {
                        DEMLineArray[z - 1] = reader.ReadLine();
                    }

                    // get xmax and ymax from input headers                               
                    DEMLineArray2 = DEMLineArray[0].Split(new char[] { ' ' });  // Number of Columns
                    int sp = 1;
                    while (DEMLineArray[sp] == "")
                    {
                        sp++;
                    }
                    xmax = int.Parse(DEMLineArray2[sp]);

                    DEMLineArray2 = DEMLineArray[1].Split(new char[] { ' ' });  // Number of Rows
                    sp = 1;
                    while (DEMLineArray2[sp] == "")
                    {
                        sp++;
                    }
                    ymax = (int.Parse(DEMLineArray2[sp]) / 3);

                    ColumnTB.Text = Convert.ToString(xmax);
                    RowsTB.Text = Convert.ToString(ymax);
                }
            }
            else if (DEMTick.Checked == false)
            {
                DEMTextBox.Enabled = false;
                DEMTextBox.ForeColor = Color.Gray;
                DEMBrowseButton.Enabled = false;
                DEMBrowseButton.ForeColor = Color.Gray;

                ColumnTB.Enabled = false;
                RowsTB.Enabled = false;
                ColumnTB.ReadOnly = true;
                RowsTB.ReadOnly = true;
                ColLabel.ForeColor = Color.Gray;
                RowLabel.ForeColor = Color.Gray;
                ColumnTB.Text = "";
                RowsTB.Text = "";
                DEMTextBox.Text = "";
            }
        }
        private void CompDEMTick_CheckedChanged(object sender, EventArgs e)
        {
            if (CompDEMTick.Checked == true)
            {
                NormLabel.ForeColor = Color.Black;
                NormTick.Enabled = true;
                WigglyLabel.ForeColor = Color.Black;
                WigglyTick.Enabled = true;
                BlockLabel.ForeColor = Color.Black;
                BlockTick.Enabled = true;
                InitPertLab.ForeColor = Color.Black;
                InitPertTick.Enabled = true;
                PertLab.ForeColor = Color.Black;
                PertTick.Enabled = true;

                DEMTick.Checked = false;

                ColumnTB.Enabled = true;
                RowsTB.Enabled = true;
                ColumnTB.ReadOnly = false;
                RowsTB.ReadOnly = false;
                ColLabel.ForeColor = Color.Black;
                RowLabel.ForeColor = Color.Black;
                ColLabel.Font = new Font(ColLabel.Font, FontStyle.Bold);
                RowLabel.Font = new Font(RowLabel.Font, FontStyle.Bold);
            }
            else if (CompDEMTick.Checked == false)
            {
                NormLabel.ForeColor = Color.Gray;
                NormTick.Enabled = false;
                NormTick.Checked = false;
                WigglyLabel.ForeColor = Color.Gray;
                WigglyTick.Enabled = false;
                WigglyTick.Checked = false;
                BlockLabel.ForeColor = Color.Gray;
                BlockTick.Enabled = false;
                BlockTick.Checked = false;
                InitPertLab.ForeColor = Color.Gray;
                InitPertTick.Enabled = false;
                InitPertTick.Checked = false;
                PertLab.ForeColor = Color.Gray;
                PertTick.Enabled = false;
                PertTick.Checked = false;

                ColumnTB.Enabled = false;
                RowsTB.Enabled = false;
                ColumnTB.ReadOnly = true;
                RowsTB.ReadOnly = true;
                ColLabel.ForeColor = Color.Gray;
                RowLabel.ForeColor = Color.Gray;
                ColLabel.Font = new Font(ColLabel.Font, FontStyle.Regular);
                RowLabel.Font = new Font(RowLabel.Font, FontStyle.Regular);
                ColumnTB.Text = "";
                RowsTB.Text = "";
            }
        }
        private void NormTick_CheckedChanged(object sender, EventArgs e)
        {
            if (NormTick.Checked == true)
            {
                WigglyTick.Checked = false;
                BlockTick.Checked = false;
                InitPertTick.Checked = false;
                PertTick.Checked = false;
            }
        }
        private void WigglyTick_CheckedChanged(object sender, EventArgs e)
        {
            if (WigglyTick.Checked == true)
            {
                NormTick.Checked = false;
                BlockTick.Checked = false;
                InitPertTick.Checked = false;
                PertTick.Checked = false;
            }
        }
        private void BlockTick_CheckedChanged(object sender, EventArgs e)
        {
            if (BlockTick.Checked == true)
            {
                NormTick.Checked = false;
                WigglyTick.Checked = false;
                InitPertTick.Checked = false;
                PertTick.Checked = false;
            }
        }
        private void InitPertTick_CheckedChanged(object sender, EventArgs e)
        {
            if (InitPertTick.Checked == true)
            {
                NormTick.Checked = false;
                WigglyTick.Checked = false;
                BlockTick.Checked = false;
                PertTick.Checked = false;
            }
        }
        private void PertTick_CheckedChanged(object sender, EventArgs e)
        {
            if (PertTick.Checked == true)
            {
                NormTick.Checked = false;
                WigglyTick.Checked = false;
                BlockTick.Checked = false;
                InitPertTick.Checked = false;
            }
        }

        // Waves
        private void WaveBrowseButton_Click(object sender, EventArgs e)
        {
            OpenFileDialog WaveFileName = new OpenFileDialog();
            WaveFileName.InitialDirectory = Directory.GetCurrentDirectory();

            if (WaveFileName.ShowDialog() == DialogResult.OK)
            {
                WaveFileTB.Text = WaveFileName.SafeFileName;

                Stream fileStream = WaveFileName.OpenFile();
                StreamReader reader = new StreamReader(fileStream);

                // Get 1st Wave Angle, Period, Height in file
                realWave_Content = reader.ReadLine();

                realWave_Content = realWave_Content.Replace("\r\n", " ");
                realWave_Content = realWave_Content.Replace("\t", " ");
                realWave_Content = Regex.Replace(realWave_Content, @"\s+", " ");
                realWave_Content = realWave_Content.Trim();
                realWave_Split = realWave_Content.Split(' ');

                fileStream.Close();

                WaveAngleIn = Convert.ToDouble(realWave_Split[0]);
                WavePeriodIn = Convert.ToDouble(realWave_Split[1]);
                WaveHeightIn = Convert.ToDouble(realWave_Split[2]);

                WALoadTB.Text = Convert.ToString(WaveAngleIn);
                WPLoadTB.Text = Convert.ToString(WavePeriodIn);
                WHLoadTB.Text = Convert.ToString(WaveHeightIn);
            }
        }
        private void WaveFileTick_CheckedChanged(object sender, EventArgs e)
        {
            if (WaveFileTick.Checked == true)
            {
                WaveBrowseButton.Enabled = true;
                WaveFileTB.Enabled = true;
                WaveFileTB.ReadOnly = false;
                WaveBrowseButton.ForeColor = Color.Black;
                WaveFileLabel.ForeColor = Color.Black;

                WALoadLab.ForeColor = Color.Black;
                WHLoadLab.ForeColor = Color.Black;
                WPLoadLab.ForeColor = Color.Black;

                ManWavTick.Checked = false;
                ManWavLabel.ForeColor = Color.Gray;
                WAngleLabel.ForeColor = Color.Gray;
                WPeriodLabel.ForeColor = Color.Gray;
                WHeightLabel.ForeColor = Color.Gray;
                WAngleTB.Text = "";
                WPeriodTB.Text = "";
                WHeightTB.Text = "";
                WAngleTB.Enabled = false;
                WPeriodTB.Enabled = false;
                WHeightTB.Enabled = false;
                WAngleTB.ReadOnly = true;
                WPeriodTB.ReadOnly = true;
                WHeightTB.ReadOnly = true;

                UA_WaveTick.Checked = false;
                UALab.ForeColor = Color.Gray;
                AsymLab.ForeColor = Color.Gray;
                HighLab.ForeColor = Color.Gray;
                AsymTB.Text = "";
                HighTB.Text = "";
                AsymTB.Enabled = false;
                HighTB.Enabled = false;
                AsymTB.ReadOnly = true;
                HighTB.ReadOnly = true;

                // CM - not using this for now
                //BinnedLabel.ForeColor = Color.Black;
                //BinnedTick.Enabled = true;
            }
            else if (WaveFileTick.Checked == false)
            {
                WaveBrowseButton.Enabled = false;
                WaveFileTB.Enabled = false;
                WaveFileTB.ReadOnly = true;
                WaveFileTB.Text = "";
                WaveBrowseButton.ForeColor = Color.Gray;
                WaveFileLabel.ForeColor = Color.Gray;

                WALoadLab.ForeColor = Color.Gray;
                WHLoadLab.ForeColor = Color.Gray;
                WPLoadLab.ForeColor = Color.Gray;
                WALoadTB.Text = "";
                WHLoadTB.Text = "";
                WPLoadTB.Text = "";

                //CM - not using this for now
                //BinnedLabel.ForeColor = Color.Gray;
                //BinnedTick.Enabled = false;
            }
        }
        private void ManWavTick_CheckedChanged(object sender, EventArgs e)
        {
            if (ManWavTick.Checked == true)
            {
                ManWavLabel.ForeColor = Color.Black;
                WHeightLabel.ForeColor = Color.Black;
                WPeriodLabel.ForeColor = Color.Black;
                WAngleLabel.ForeColor = Color.Black;
                WHeightTB.Enabled = true;
                WPeriodTB.Enabled = true;
                WAngleTB.Enabled = true;
                WAngleTB.ReadOnly = false;
                WPeriodTB.ReadOnly = false;
                WHeightTB.ReadOnly = false;

                WaveFileTick.Checked = false;
                WaveBrowseButton.Enabled = false;
                WaveFileTB.Enabled = false;
                WaveFileTB.ReadOnly = true;
                WaveBrowseButton.ForeColor = Color.Gray;
                WaveFileLabel.ForeColor = Color.Gray;
                WALoadLab.ForeColor = Color.Gray;
                WHLoadLab.ForeColor = Color.Gray;
                WPLoadLab.ForeColor = Color.Gray;

                UA_WaveTick.Checked = false;
                UALab.ForeColor = Color.Gray;
                AsymLab.ForeColor = Color.Gray;
                HighLab.ForeColor = Color.Gray;
                AsymTB.Text = "";
                HighTB.Text = "";
                AsymTB.Enabled = false;
                HighTB.Enabled = false;
                AsymTB.ReadOnly = true;
                HighTB.ReadOnly = true;

                //BinnedTick.Checked = false;
            }
            else if (ManWavTick.Checked == false)
            {
                ManWavLabel.ForeColor = Color.Gray;
                WHeightLabel.ForeColor = Color.Gray;
                WPeriodLabel.ForeColor = Color.Gray;
                WAngleLabel.ForeColor = Color.Gray;
                WHeightTB.Enabled = false;
                WPeriodTB.Enabled = false;
                WAngleTB.Enabled = false;
                WHeightTB.Text = "";
                WPeriodTB.Text = "";
                WAngleTB.Text = "";
            }
        }
        private void UA_WaveTickTick_CheckedChanged(object sender, EventArgs e)
        {
            if (UA_WaveTick.Checked == true)
            {
                UA_WaveTick.Checked = true;
                UALab.ForeColor = Color.Black;
                AsymLab.ForeColor = Color.Black;
                HighLab.ForeColor = Color.Black;
                AsymTB.Enabled = true;
                HighTB.Enabled = true;
                AsymTB.ReadOnly = false;
                HighTB.ReadOnly = false;

                WaveFileTick.Checked = false;
                WaveBrowseButton.Enabled = false;
                WaveFileTB.Enabled = false;
                WaveFileTB.ReadOnly = true;
                WaveBrowseButton.ForeColor = Color.Gray;
                WaveFileLabel.ForeColor = Color.Gray;
                WALoadLab.ForeColor = Color.Gray;
                WHLoadLab.ForeColor = Color.Gray;
                WPLoadLab.ForeColor = Color.Gray;

                ManWavTick.Checked = false;
                WHeightLabel.ForeColor = Color.Gray;
                WPeriodLabel.ForeColor = Color.Gray;
                WAngleLabel.ForeColor = Color.Gray;
                WHeightTB.Enabled = false;
                WPeriodTB.Enabled = false;
                WAngleTB.Enabled = false;
                WHeightTB.ReadOnly = true;
                WPeriodTB.ReadOnly = true;
                WAngleTB.ReadOnly = true;
                WHeightTB.Text = "";
                WPeriodTB.Text = "";
                WAngleTB.Text = "";
            }
            else if (UA_WaveTick.Checked == false)
            {
                UA_WaveTick.Checked = false;
                UALab.ForeColor = Color.Gray;
                AsymLab.ForeColor = Color.Gray;
                HighLab.ForeColor = Color.Gray;
                AsymTB.Text = "";
                HighTB.Text = "";
                AsymTB.Enabled = false;
                HighTB.Enabled = false;
                AsymTB.ReadOnly = true;
                HighTB.ReadOnly = true;
            }
        }

        /*
        private void WaveFileTick_CheckedChanged(object sender, EventArgs e)
        {
            if (WaveFileTick.Checked == true)
            {
                WaveBrowseButton.Enabled = true;
                WaveFileTB.Enabled = true;
                WaveFileTB.ReadOnly = false;
                WaveBrowseButton.ForeColor = Color.Black;
                WaveFileLabel.ForeColor = Color.Black;

                WALoadLab.ForeColor = Color.Black;
                WHLoadLab.ForeColor = Color.Black;
                WPLoadLab.ForeColor = Color.Black;

                BinnedLabel.ForeColor = Color.Black;
                BinnedTick.Enabled = true;

                ManWavTick.Checked = false;
            }
            else if (WaveFileTick.Checked == false)
            {
                WaveBrowseButton.Enabled = false;
                WaveFileTB.Enabled = false;
                WaveFileTB.ReadOnly = true;
                WaveFileTB.Text = "";
                WaveBrowseButton.ForeColor = Color.Gray;
                WaveFileLabel.ForeColor = Color.Gray;

                BinnedLabel.ForeColor = Color.Gray;
                BinnedTick.Enabled = false;

                WALoadLab.ForeColor = Color.Gray;
                WHLoadLab.ForeColor = Color.Gray;
                WPLoadLab.ForeColor = Color.Gray;
                WALoadTB.Text = "";
                WHLoadTB.Text = "";
                WPLoadTB.Text = "";
            }
        }
        private void WaveBrowseButton_Click(object sender, EventArgs e)
        {
            OpenFileDialog WaveFileName = new OpenFileDialog();
            WaveFileName.InitialDirectory = Directory.GetCurrentDirectory();

            if (WaveFileName.ShowDialog() == DialogResult.OK)
            {
                WaveFileTB.Text = WaveFileName.SafeFileName;

                Stream fileStream = WaveFileName.OpenFile();
                StreamReader reader = new StreamReader(fileStream);

                // Get 1st Wave Angle, Period, Height in file
                realWave_Content = reader.ReadLine();

                realWave_Content = realWave_Content.Replace("\r\n", " ");
                realWave_Content = realWave_Content.Replace("\t", " ");
                realWave_Content = Regex.Replace(realWave_Content, @"\s+", " ");
                realWave_Content = realWave_Content.Trim();
                realWave_Split = realWave_Content.Split(' ');

                fileStream.Close();

                WaveAngleIn = Convert.ToDouble(realWave_Split[0]);
                WavePeriodIn = Convert.ToDouble(realWave_Split[1]);
                WaveHeightIn = Convert.ToDouble(realWave_Split[2]);

                WALoadTB.Text = Convert.ToString(WaveAngleIn);
                WPLoadTB.Text = Convert.ToString(WavePeriodIn);
                WHLoadTB.Text = Convert.ToString(WaveHeightIn);
            }
        }
        private void ManWavTick_CheckedChanged(object sender, EventArgs e)
        {
            if (ManWavTick.Checked == true)
            {
                WHeightLabel.ForeColor = Color.Black;
                WPeriodLabel.ForeColor = Color.Black;
                WAngleLabel.ForeColor = Color.Black;
                WHeightTB.Enabled = true;
                WPeriodTB.Enabled = true;
                WAngleTB.Enabled = true;

                WaveFileTick.Checked = false;
                BinnedTick.Checked = false;
            }
            else if (ManWavTick.Checked == false)
            {
                WHeightLabel.ForeColor = Color.Gray;
                WPeriodLabel.ForeColor = Color.Gray;
                WAngleLabel.ForeColor = Color.Gray;
                WHeightTB.Enabled = false;
                WPeriodTB.Enabled = false;
                WAngleTB.Enabled = false;
                WHeightTB.Text = "";
                WPeriodTB.Text = "";
                WAngleTB.Text = "";
            }
        }
        private void UA_WaveTickTick_CheckedChanged(object sender, EventArgs e)
        {
            if (UA_WaveTick.Checked == true)
            {
                WaveIn = 0;
            }
        }
        */
        
        // Tides
        private void DoTidesTick_CheckedChanged(object sender, EventArgs e)
        {
            if (DoTidesTick.Checked == true)
            {
                LowTideLab.ForeColor = Color.Black;
                LowTideTB.Enabled = true;
                LowTideTB.ReadOnly = false;

                HighTideLab.ForeColor = Color.Black;
                HighTideTB.Enabled = true;
                HighTideTB.ReadOnly = false;
                
            }
            else if (DoTidesTick.Checked == false)
            {
                LowTideLab.ForeColor = Color.Gray;
                LowTideTB.Enabled = false;
                LowTideTB.ReadOnly = true;
                LowTideTB.Text = "";

                HighTideLab.ForeColor = Color.Gray;
                HighTideTB.Enabled = false;
                HighTideTB.ReadOnly = true;
                HighTideTB.Text = "";
            }
        }

        // SLR
        private void DoSLRTick_CheckedChanged(object sender, EventArgs e)
        {
            if (DoSLRTick.Checked == true)
            {
                SLRLab.ForeColor = Color.Black;
                SLR_TB.Enabled = true;
                SLR_TB.ReadOnly = false;

                RateSLRLab.ForeColor = Color.Black;
                RateSLR_TB.Enabled = true;
                RateSLR_TB.ReadOnly = false;

                StepSLR_Lab.ForeColor = Color.Black;
                StepSLR_Tick.Enabled = true;
            }
            else if (DoTidesTick.Checked == false)
            {
                SLRLab.ForeColor = Color.Gray;
                SLR_TB.Enabled = false;
                SLR_TB.ReadOnly = true;
                SLR_TB.Text = "";

                RateSLRLab.ForeColor = Color.Gray;
                RateSLR_TB.Enabled = false;
                RateSLR_TB.ReadOnly = true;
                RateSLR_TB.Text = "";

                StepSLR_Lab.ForeColor = Color.Gray;
                StepSLR_Tick.Checked = false;
                StepSLR_Tick.Enabled = false;
            }
        }

        // Sources&Sinks
        private void SourceTick_CheckedChanged(object sender, EventArgs e)
        {
            if (SourceTick.Checked == true)
            {
                NumSourceLab.ForeColor = Color.Black;
                NumSourceTB.Enabled = true;
                NumSourceTB.ReadOnly = false;

                ColSourceTick.Checked = false; 
                ColSourceLab.ForeColor = Color.Black;
                ColSourceTick.Enabled = true;

                XSourceLab.ForeColor = Color.Black;
                XSourceTB.Enabled = true;
                XSourceTB.ReadOnly = false;
                YSourceLab.ForeColor = Color.Black;
                YSourceTB.Enabled = true;
                YSourceTB.ReadOnly = false;
            }
            else if (SourceTick.Checked == false)
            {
                NumSourceLab.ForeColor = Color.Gray;
                NumSourceTB.Enabled = false;
                NumSourceTB.ReadOnly = true;
                NumSourceTB.Text = "";

                ColSourceLab.ForeColor = Color.Gray;
                ColSourceTick.Enabled = false;

                XSourceLab.ForeColor = Color.Gray;
                XSourceTB.Enabled = false;
                XSourceTB.ReadOnly = true;
                XSourceTB.Text = "";
                YSourceLab.ForeColor = Color.Gray;
                YSourceTB.Enabled = false;
                YSourceTB.ReadOnly = true;
                YSourceTB.Text = "";
            }
        }       
        private void SinkTick_CheckedChanged(object sender, EventArgs e)
        {
            if (SinkTick.Checked == true)
            {
                NumSinkLab.ForeColor = Color.Black;
                NumSinkTB.Enabled = true;
                NumSinkTB.ReadOnly = false;

                ColSinkTick.Checked = false; 
                ColSinkLab.ForeColor = Color.Black;
                ColSinkTick.Enabled = true;

                XSinkLab.ForeColor = Color.Black;
                XSinkTB.Enabled = true;
                XSinkTB.ReadOnly = false;
                YSinkLab.ForeColor = Color.Black;
                YSinkTB.Enabled = true;
                YSinkTB.ReadOnly = false;

                SinkinessLab.ForeColor = Color.Black;
                SinkinessTB.Enabled = true;
                SinkinessTB.ReadOnly = false;
            }
            else if (SinkTick.Checked == false)
            {
                NumSinkLab.ForeColor = Color.Gray;
                NumSinkTB.Enabled = false;
                NumSinkTB.ReadOnly = true;
                NumSinkTB.Text = "";

                ColSinkLab.ForeColor = Color.Gray;
                ColSinkTick.Enabled = false;

                XSinkLab.ForeColor = Color.Gray;
                XSinkTB.Enabled = false;
                XSinkTB.ReadOnly = true;
                XSinkTB.Text = "";
                YSinkLab.ForeColor = Color.Gray;
                YSinkTB.Enabled = false;
                YSinkTB.ReadOnly = true;
                YSinkTB.Text = "";

                SinkinessLab.ForeColor = Color.Gray;
                SinkinessTB.Enabled = false;
                SinkinessTB.ReadOnly = true;
                SinkinessTB.Text = "";
            }
        }


        private void ColSinkTick_CheckedChanged(object sender, EventArgs e)
        {
            if(ColSinkTick.Checked == true)
            {
                YSinkLab.ForeColor = Color.Gray;
                YSinkTB.Text = "";
                YSinkTB.Enabled = false;
                YSinkTB.ReadOnly = true;
            }
            else if(ColSinkTick.Checked == false)
            {
                YSinkLab.ForeColor = Color.Black;
                YSinkTB.Enabled = true;
                YSinkTB.ReadOnly = false;
            }
        }
        private void ColSourceTick_CheckedChanged(object sender, EventArgs e)
        {
            if (ColSourceTick.Checked == true)
            {
                YSourceLab.ForeColor = Color.Gray;
                YSourceTB.Text = "";
                YSourceTB.Enabled = false;
                YSourceTB.ReadOnly = true;
            }
            else if (ColSourceTick.Checked == false)
            {
                YSourceLab.ForeColor = Color.Black;
                YSourceTB.Enabled = true;
                YSourceTB.ReadOnly = false;
            }
        }
        private void toolTip1_Popup(object sender, PopupEventArgs e)
        {

        }

        //Debug
        private void SandOutputButton_Click(object sender, EventArgs e)
        {
            int x, y;
            StreamWriter percentSandFile = new StreamWriter("TEST_FILES/percentSand" + counter + ".dat");

            percentSandFile.Write(counter + Environment.NewLine);

            for (y = ymax-1; y >= 0; y--)
            {
                for (x = 0; x < pbEnd; x++)
                {
                    percentSandFile.Write(TElevationDomain[x, y] + " ");
                }

                percentSandFile.Write(Environment.NewLine);
            }
            percentSandFile.Close();
        }



        

    }

    class point
    {
        //lat long variables
        public double xcoord;
        public double ycoord;
        double transParallelX = 446.448;
        double transParallelY = -125.157;
        double transParallelZ = 542.060;
        double scaleChange = -20.4894 * 0.000001;
        double rotX = (0.1502 / 3600) * (Math.PI / 180);
        double rotY = (0.2470 / 3600) * (Math.PI / 180);
        double rotZ = (0.8421 / 3600) * (Math.PI / 180);
        double a = 6377563.396; //airy 1830 semi-major axis
        double b = 6356256.910; //airy 1830 semi-minor axis
        double a2 = 6378137.000;
        double b2 = 6356752.3142;
        double eSquared = 0;
        double eSquared2 = 0;
        double nO = -100000;//northing of true origin
        double eO = 400000;//easting of true origin
        double fO = 0.9996012717;//scale factor
        double latTrue = 49.0 * (Math.PI / 180.0);//latitude of true origin
        double longTrue = -2.0 * (Math.PI / 180.0);//longitude of true origin
        double psiHash, MBig, v, v2, v3, nLittle, rho, nSquare = 0;
        double vii, viii, ix, Tx2, xi, xii, xiia = 0;
        double helmertX, helmertY, helmertZ, cartX, cartY, cartZ;
        double Height2 = 0;
        double finalLati, finalLongi, latiRad, longiRad = 0;
        double rootXYSqr = 0;
        double PHI1, PHI2, PHI = 0;

        public point(double theXcoord, double theYcoord)//constructor
        {
            this.xcoord = theXcoord;
            this.ycoord = theYcoord;
        }

        public void transformPoint()//british os to lat long
        {
            eSquared = (Math.Pow(a, 2) - Math.Pow(b, 2)) / Math.Pow(a, 2);
            Height2 = 0;

            //OSGB36 easting and northing to OSGB36 latitude and longitude (lower left corner of DTM)
            psiHash = ((this.ycoord - nO) / (a * fO)) + latTrue;
            nLittle = (a - b) / (a + b);
            MBig = b * fO * (((1 + nLittle + ((5.0 / 4.0) * Math.Pow(nLittle, 2)) + ((5.0 / 4.0) * Math.Pow(nLittle, 3))) * (psiHash -
                     latTrue))
               - (((3.0 * nLittle) + (3.0 * Math.Pow(nLittle, 2)) + ((21.0 / 8.0) * Math.Pow(nLittle, 3))) *
                     Math.Sin(psiHash - latTrue) * Math.Cos(psiHash + latTrue))
               + (((15.0 / 8.0 * Math.Pow(nLittle, 2)) + (15.0 / 8.0 * Math.Pow(nLittle, 3))) * Math.Sin(2.0 * (psiHash - latTrue)) * Math.Cos(2.0 * (psiHash + latTrue)))
               - ((35.0 / 24.0 * Math.Pow(nLittle, 3)) * Math.Sin(3.0 * (psiHash - latTrue)) * Math.Cos(3.0 * (psiHash + latTrue))));

            if (Math.Abs((this.ycoord - nO - MBig)) >= 0.01)
            {
                while (Math.Abs((this.ycoord - nO - MBig)) >= 0.01)
                {
                    psiHash = ((this.ycoord - nO - MBig) / (a * fO)) + psiHash;
                    MBig = b * fO * (((1 + nLittle + ((5.0 / 4.0) * Math.Pow(nLittle, 2)) + ((5.0 / 4.0) * Math.Pow(nLittle, 3))) * (psiHash -
                       latTrue))
                 - (((3.0 * nLittle) + (3.0 * Math.Pow(nLittle, 2)) + ((21.0 / 8.0) * Math.Pow(nLittle, 3))) *
                       Math.Sin(psiHash - latTrue) * Math.Cos(psiHash + latTrue))
                 + (((15.0 / 8.0 * Math.Pow(nLittle, 2)) + (15.0 / 8.0 * Math.Pow(nLittle, 3))) * Math.Sin(2.0 * (psiHash - latTrue)) * Math.Cos(2.0 * (psiHash + latTrue)))
                 - ((35.0 / 24.0 * Math.Pow(nLittle, 3)) * Math.Sin(3.0 * (psiHash - latTrue)) * Math.Cos(3.0 * (psiHash + latTrue))));
                }
            }

            v = a * fO * Math.Pow(1 - eSquared * Math.Pow(Math.Sin(psiHash), 2), -.5);
            rho = a * fO * (1 - eSquared) * Math.Pow(1.0 - eSquared * Math.Pow(Math.Sin(psiHash), 2), -1.5);
            nSquare = v / rho - 1.0;
            vii = (Math.Tan(psiHash)) / (2.0 * rho * v);
            viii = ((Math.Tan(psiHash)) / (24.0 * rho * Math.Pow(v, 3))) * (5 + 3.0 * Math.Pow(Math.Tan(psiHash), 2) + nSquare - 9.0 * (Math.Pow(Math.Tan(psiHash), 2) * nSquare));
            ix = (Math.Tan(psiHash) / ((720.0 * rho * Math.Pow(v, 5)))) * (61 + 90.0 * Math.Pow(Math.Tan(psiHash), 2) + 45.0 * Math.Pow(Math.Tan(psiHash), 4));
            Tx2 = (1.0 / Math.Cos(psiHash)) / v;
            xi = (1.0 / Math.Cos(psiHash)) / (6.0 * Math.Pow(v, 3)) * ((v / rho) + (2.0 * Math.Pow(Math.Tan(psiHash), 2)));
            xii = (1.0 / Math.Cos(psiHash)) / (120.0 * Math.Pow(v, 5)) * (5.0 + (28.0 * Math.Pow(Math.Tan(psiHash), 2)) + (24.0 * Math.Pow(Math.Tan(psiHash), 4)));
            xiia = ((1.0 / Math.Cos(psiHash)) / (5040.0 * Math.Pow(v, 7))) * (61.0 + (662.0 * Math.Pow(Math.Tan(psiHash), 2)) + (1320.0 * Math.Pow(Math.Tan(psiHash), 4)) + (720.0 * Math.Pow(Math.Tan(psiHash), 6)));
            latiRad = psiHash - (vii * Math.Pow((this.xcoord - eO), 2)) + (viii * Math.Pow((this.xcoord - eO), 4)) - (ix * Math.Pow((this.xcoord - eO), 6));
            longiRad = longTrue + (Tx2 * (this.xcoord - eO)) - (xi * (Math.Pow((this.xcoord - eO), 3))) + (xii * (Math.Pow((this.xcoord - eO), 5))) - (xiia * (Math.Pow((this.xcoord - eO), 7)));
 
            v2 = a / (Math.Sqrt(1 - (eSquared * ((Math.Pow(Math.Sin(latiRad), 2))))));
            cartX = (v2 + Height2) * Math.Cos(latiRad) * Math.Cos(longiRad);
            cartY = (v2 + Height2) * (Math.Cos(latiRad) * Math.Sin(longiRad));
            cartZ = ((v2 * (1 - eSquared)) + Height2) * Math.Sin(latiRad);
 
            helmertX = cartX + (cartX * scaleChange) - (cartY * rotZ) + (cartZ * rotY) + transParallelX;
            helmertY = (cartX * rotZ) + cartY + (cartY * scaleChange) - (cartZ * rotX) + transParallelY;
            helmertZ = (-1 * cartX * rotY) + (cartY * rotX) + cartZ + (cartZ * scaleChange) + transParallelZ;
                            
            rootXYSqr = Math.Sqrt((Math.Pow(helmertX, 2)) + (Math.Pow(helmertY, 2)));
            eSquared2 = (Math.Pow(a2, 2) - Math.Pow(b2, 2)) / Math.Pow(a2, 2);
            PHI1 = Math.Atan(helmertZ / (rootXYSqr * (1 - eSquared2)));
            v3 = a2 / (Math.Sqrt(1.0 - (eSquared2 * ((Math.Pow(Math.Sin(PHI1), 2))))));
            PHI2 = Math.Atan((helmertZ + (eSquared2 * v3 * (Math.Sin(PHI1)))) / rootXYSqr);

            while (Math.Abs(PHI1 - PHI2) > 0.000000001)
            {
                PHI1 = PHI2;
                v3 = a2 / (Math.Sqrt(1 - (eSquared2 * ((Math.Pow(Math.Sin(PHI1), 2))))));
                PHI2 = Math.Atan((helmertZ + (eSquared2 * v3 * (Math.Sin(PHI1)))) / rootXYSqr);
            }

            PHI = PHI2;
            finalLati = PHI * (180.0 / Math.PI);
            finalLongi = (Math.Atan(helmertY / helmertX)) * (180.0 / Math.PI);
            this.xcoord = finalLongi;
            this.ycoord = finalLati;
        }
    }
}


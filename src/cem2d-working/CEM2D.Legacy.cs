 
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
        /* This version is for the volumes */
        void FindNextTideCell_1(int x, int y, int z)
        {
            // Function to find next cell that is beach moving in the general positive X direction
            // changes global variables NextX and NextY, coordinates for the next beach cell
            // This function will use but not affect the global arrays:  AllBeach [][], X[], and Y[]

            // Came from left
            if ((Y[z - 1] == Y[z]) && (X[z - 1] == X[z] - 1))
            {
                // Top
                if (AboveWater[x, y + 1] == 1)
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
                else if (AboveWater[x + 1, y + 1] == 1)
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
                else if (AboveWater[x + 1, y] == 1)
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
                else if (AboveWater[x + 1, y - 1] == 1)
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
                else if (AboveWater[x, y - 1] == 1)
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
                else if (AboveWater[x - 1, y - 1] == 1)
                {
                    NextX = x - 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Left
                else if (AboveWater[x - 1, y] == 1)
                {
                    NextX = x - 1;
                    NextY = y;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }

            }


            // Came from top left                
            else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z] - 1))
            {
                // Top Right
                if (AboveWater[x + 1, y + 1] == 1)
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
                else if (AboveWater[x + 1, y] == 1)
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
                else if (AboveWater[x + 1, y - 1] == 1)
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
                else if (AboveWater[x, y - 1] == 1)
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
                else if (AboveWater[x - 1, y - 1] == 1)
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
                else if (AboveWater[x - 1, y] == 1)
                {
                    NextX = x - 1;
                    NextY = y;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Top Left
                else if (AboveWater[x - 1, y + 1] == 1)
                {
                    NextX = x - 1;
                    NextY = y + 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }

            }


            // Came from above
            else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z]))
            {
                // Right
                if (AboveWater[x + 1, y] == 1)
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
                else if (AboveWater[x + 1, y - 1] == 1)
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
                else if (AboveWater[x, y - 1] == 1)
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
                else if (AboveWater[x - 1, y - 1] == 1)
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
                else if (AboveWater[x - 1, y] == 1)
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
                else if (AboveWater[x - 1, y + 1] == 1)
                {
                    NextX = x - 1;
                    NextY = y + 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Above
                else if (AboveWater[x, y + 1] == 1)
                {
                    NextX = x;
                    NextY = y + 1;
                    BehindX = NextX - 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
            }


            // Came from upper right
            else if ((Y[z - 1] == Y[z] + 1) && (X[z - 1] == X[z] + 1))
            {
                // Bottom Right
                if (AboveWater[x + 1, y - 1] == 1)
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
                else if (AboveWater[x, y - 1] == 1)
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
                else if (AboveWater[x - 1, y - 1] == 1)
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
                else if (AboveWater[x - 1, y] == 1)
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
                else if (AboveWater[x - 1, y + 1] == 1)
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
                else if (AboveWater[x, y + 1] == 1)
                {
                    NextX = x;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Upper Right
                else if (AboveWater[x + 1, y + 1] == 1)
                {
                    NextX = x + 1;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
            }

            // Came from right                
            else if ((Y[z - 1] == Y[z]) && (X[z - 1] == X[z] + 1))
            {
                // Bottom
                if (AboveWater[x, y - 1] == 1)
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
                else if (AboveWater[x - 1, y - 1] == 1)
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
                else if (AboveWater[x - 1, y] == 1)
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
                else if (AboveWater[x - 1, y + 1] == 1)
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
                else if (AboveWater[x, y + 1] == 1)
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
                else if (AboveWater[x + 1, y + 1] == 1)
                {
                    NextX = x + 1;
                    NextY = y + 1;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Right
                else if (AboveWater[x + 1, y] == 1)
                {
                    NextX = x + 1;
                    NextY = y;
                    BehindX = NextX;
                    BehindY = NextY + 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
            }

            // Came from lower right
            else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z] + 1))
            {
                // Bottom left
                if (AboveWater[x - 1, y - 1] == 1)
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
                else if (AboveWater[x - 1, y] == 1)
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
                else if (AboveWater[x - 1, y + 1] == 1)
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
                else if (AboveWater[x, y + 1] == 1)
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
                else if (AboveWater[x + 1, y + 1] == 1)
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
                else if (AboveWater[x + 1, y] == 1)
                {
                    NextX = x + 1;
                    NextY = y;
                    BehindX = NextX + 1;
                    BehindY = NextY;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }

                // LowerRight
                else if (AboveWater[x + 1, y - 1] == 1)
                {
                    NextX = x + 1;
                    NextY = y - 1;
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
            }
            // Came from below 
            else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z]))
            {
                // Left
                if (AboveWater[x - 1, y] == 1)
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
                else if (AboveWater[x - 1, y + 1] == 1)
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
                else if (AboveWater[x, y + 1] == 1)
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
                else if (AboveWater[x + 1, y + 1] == 1)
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
                else if (AboveWater[x + 1, y] == 1)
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
                else if (AboveWater[x + 1, y - 1] == 1)
                {
                    NextX = x + 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
                // Below
                else if (AboveWater[x, y - 1] == 1)
                {
                    NextX = x;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
            }

            // Came from bottom left
            else if ((Y[z - 1] == Y[z] - 1) && (X[z - 1] == X[z] - 1))
            {
                // Top Left
                if (AboveWater[x - 1, y + 1] == 1)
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
                else if (AboveWater[x, y + 1] == 1)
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
                else if (AboveWater[x + 1, y + 1] == 1)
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
                else if (AboveWater[x + 1, y] == 1)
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
                else if (AboveWater[x + 1, y - 1] == 1)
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
                else if (AboveWater[x, y - 1] == 1)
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
                else if (AboveWater[x - 1, y - 1] == 1)
                {
                    NextX = x - 1;
                    NextY = y - 1;
                    BehindX = NextX;
                    BehindY = NextY - 1;
                    //BehindX = x;
                    //BehindY = y;
                    return;
                }
            }
        }

        void FindNextTideCell_Jan23(int x, int y, int z)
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

        ///Diffusion for X[i] Y[i]
        void OopsImDiffusing_old()
        {

            int CellCount = 0;
            int xHolder;
            int s = 0;

            //for (int k = 1; k < TotalBeachCells - 1; k++)
            //{
            //    if (TElevationDomain[X[k], Y[k]] > (maxDomainDepth + WaterLevel + 2))
            //    {
            //        double extra = (((TElevationDomain[X[k], Y[k]] - (maxDomainDepth + WaterLevel + 0.5)) * CellWidth * CellWidth));
            //        Volume[X[k], Y[k]] -= extra;

            //        if (direction[k] == 1)  // Up
            //        {
            //            extra = extra / numCells[k];

            //            for (int j = 0; j < numCells[k]; j++)
            //            {
            //                Volume[X[k], Y[k] + j] += extra;
            //            }
            //        }
            //        else if (direction[k] == 3)  // Right
            //        {
            //            extra = extra / numCells[k];
            //            xHolder = X[k];

            //            for (int j = 0; j < numCells[k]; j++)
            //            {
            //                if (xHolder + s > pbEnd - 1)
            //                {
            //                    xHolder = 0;
            //                    s = 0;
            //                    Volume[xHolder + s, Y[k]] += extra;
            //                    s++;
            //                }
            //                else
            //                {
            //                    Volume[xHolder + s, Y[k]] += extra;
            //                    s++;
            //                }
            //            }
            //        }
            //        else if (direction[k] == 5)  // Bottom
            //        {
            //            extra = extra / numCells[k];

            //            for (int j = 0; j < numCells[k]; j++)
            //            {
            //                Volume[X[k], Y[k] - j] += extra;
            //            }
            //        }
            //        else if (direction[k] == 7)  // Left
            //        {
            //            extra = extra / numCells[k];

            //            xHolder = X[k];

            //            for (int j = 0; j < numCells[k]; j++)
            //            {
            //                if (xHolder - s < 0)
            //                {
            //                    xHolder = pbEnd - 1;
            //                    s = 0;
            //                    Volume[xHolder - s, Y[k]] += extra;
            //                    s++;
            //                }
            //                else
            //                {
            //                    Volume[xHolder - s, Y[k]] += extra;
            //                    s++;
            //                }
            //            }
            //        }
            //    }
            //}


            //for (int i = 1; i < TotalBeachCells - 1; i++)
            //{
            //    int count = 0;
            //    double extra = 0;
            //    int a = 0;
            //    int b = 0;

            //    if (TElevationDomain[X[i] + a, Y[i] + b] > (maxDomainDepth + WaterLevel + 0.005))
            //    {
            //        if (AboveWater[X[i] + a, Y[i] + b + 1] == 0)            // Top
            //        {
            //            count++;
            //        }
            //        //if (AboveWater[X[i] + 1, Y[i] + 1] == 0)       // Top right
            //        //{
            //        //    count++;
            //        //}
            //        if (AboveWater[X[i] + a + 1, Y[i] + b] == 0)       // Right
            //        {
            //            count++;
            //        }
            //        //if (AboveWater[X[i] + 1, Y[i] - 1] == 0)       // Bottom Right
            //        //{
            //        //    count++;
            //        //}
            //        if (AboveWater[X[i] - a, Y[i] - b - 1] == 0)       // Bottom
            //        {
            //            count++;
            //        }
            //        //if (AboveWater[X[i] - 1, Y[i] - 1] == 0)       // Bottom Left
            //        //{
            //        //    count++;
            //        //}
            //        if (AboveWater[X[i] - a - 1, Y[i] - b] == 0)       // Left
            //        {
            //            count++;
            //        }
            //        //if (AboveWater[X[i] - 1, Y[i] + 1] == 0)       // Top Left
            //        //{
            //        //    count++;
            //        //}

            //        extra = ((TElevationDomain[X[i], Y[i]] - (maxDomainDepth + WaterLevel + 0.0025)) / count) * CellWidth * CellWidth;
            //        Volume[X[i], Y[i]] -= (extra * count);

            //        if (AboveWater[X[i] + a, Y[i] + b + 1] == 0)        // Top
            //        {
            //            Volume[X[i] + a, Y[i] + b + 1] += extra;
            //        }
            //        //if (AboveWater[X[i] + 1, Y[i] + 1] == 0)       // Top right
            //        //{
            //        //    Volume[X[i] + 1, Y[i] + 1] += extra;
            //        //}
            //        if (AboveWater[X[i] + a + 1, Y[i] + b] == 0)       // Right
            //        {
            //            Volume[X[i] + a + 1, Y[i] + b] += extra;
            //        }
            //        //if (AboveWater[X[i] + 1, Y[i] - 1] == 0)       // Bottom Right
            //        //{
            //        //    Volume[X[i] + 1, Y[i] - 1] += extra;
            //        //}
            //        if (AboveWater[X[i] - a, Y[i] - b - 1] == 0)       // Bottom
            //        {
            //            Volume[X[i] - a, Y[i] - b - 1] += extra;
            //        }
            //        //if (AboveWater[X[i] - 1, Y[i] - 1] == 0)       // Bottom Left
            //        //{
            //        //    Volume[X[i] - 1, Y[i] - 1] += extra;
            //        //}
            //        if (AboveWater[X[i] - a - 1, Y[i] - b] == 0)       // Left
            //        {
            //            Volume[X[i] - a - 1, Y[i] - b] += extra;
            //        }
            //        //if (AboveWater[X[i] - 1, Y[i] + 1] == 0)       // Top Left
            //        //{
            //        //    Volume[X[i] - 1, Y[i] + 1] += extra;
            //        //}
            //    }



                //else if (TElevationDomain[X[i], Y[i]] < (maxDomainDepth + WaterLevel - 1))
                //{
                //    if (AboveWater[X[i], Y[i] + 1] == 1)            // Top
                //    {
                //        count++;
                //    }
                //    if (AboveWater[X[i] + 1, Y[i] + 1] == 1)       // Top right
                //    {
                //        count++;
                //    }
                //    if (AboveWater[X[i] + 1, Y[i]] == 1)       // Right
                //    {
                //        count++;
                //    }
                //    if (AboveWater[X[i] + 1, Y[i] - 1] == 1)       // Bottom Right
                //    {
                //        count++;
                //    }
                //    if (AboveWater[X[i], Y[i] - 1] == 1)       // Bottom
                //    {
                //        count++;
                //    }
                //    if (AboveWater[X[i] - 1, Y[i] - 1] == 1)       // Bottom Left
                //    {
                //        count++;
                //    }
                //    if (AboveWater[X[i] - 1, Y[i]] == 1)       // Left
                //    {
                //        count++;
                //    }
                //    if (AboveWater[X[i] - 1, Y[i] + 1] == 1)       // Top Left
                //    {
                //        count++;
                //    }

                //    extra = (((maxDomainDepth + WaterLevel - 0.5) - TElevationDomain[X[i], Y[i]]) / count) * CellWidth * CellWidth;
                //    Volume[X[i], Y[i]] += (extra * count);

                //    if (AboveWater[X[i], Y[i] + 1] == 0)            // Top
                //    {
                //        Volume[X[i], Y[i] + 1] -= extra;
                //    }
                //    if (AboveWater[X[i] + 1, Y[i] + 1] == 0)       // Top right
                //    {
                //        Volume[X[i] + 1, Y[i] + 1] -= extra;
                //    }
                //    if (AboveWater[X[i] + 1, Y[i]] == 0)       // Right
                //    {
                //        Volume[X[i] + 1, Y[i]] -= extra;
                //    }
                //    if (AboveWater[X[i] + 1, Y[i] - 1] == 0)       // Bottom Right
                //    {
                //        Volume[X[i] + 1, Y[i] - 1] -= extra;
                //    }
                //    if (AboveWater[X[i], Y[i] - 1] == 0)       // Bottom
                //    {
                //        Volume[X[i], Y[i] - 1] -= extra;
                //    }
                //    if (AboveWater[X[i] - 1, Y[i] - 1] == 0)       // Bottom Left
                //    {
                //        Volume[X[i] - 1, Y[i] - 1] -= extra;
                //    }
                //    if (AboveWater[X[i] - 1, Y[i]] == 0)       // Left
                //    {
                //        Volume[X[i] - 1, Y[i]] -= extra;
                //    }
                //    if (AboveWater[X[i] - 1, Y[i] + 1] == 0)       // Top Left
                //    {
                //        Volume[X[i] - 1, Y[i] + 1] -= extra;
                //    }
                //}
            //}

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
            double HeightThresholdDry = 4;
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

            for (repeat = 0; repeat < 2; repeat++)
            {
                //if (counter % 10 != 0)
                //{
                    //    //Loop through the array and apply diffusion
                    //    for (i = 1; i < TotalBeachCells - 1; i++)
                    //    {
                    //        Count = 0;

                    //        // What are the values in the cells?
                    //        Values[0] = TElevationDomain[X[i], Y[i + 1]];       //Top                        
                    //        Values[1] = TElevationDomain[X[i + 1], Y[i]];       // Right
                    //        Values[2] = TElevationDomain[X[i], Y[i - 1]];        // Bottom
                    //        Values[3] = TElevationDomain[X[i - 1], Y[i]];        // left

                    //        // What is the HeightDiff between cell x and its neighbours?
                    //        for (n = 0; n < HeightDiff.Length - 1; n++)
                    //        {
                    //            HeightDiff[n] = TElevationDomain[X[i], Y[i]] - Values[n];
                    //        }

                    //        // How much material is needed to make cells stable?
                    //        for (n = 0; n < HeightDiff.Length - 1; n++)
                    //        {
                    //            // Done this so I don't get weird numbers if there is a higher neighbour.. this might cause other problems (est. too much available)
                    //            if (HeightDiff[n] < 0)
                    //            {
                    //                HeightDiff[n] = 0;
                    //            }

                    //            AmountStable[n] = ((HeightDiff[n] - HeightThresholdDry) / 2);

                    //            if (AmountStable[n] < 0)
                    //            {
                    //                AmountStable[n] = 0;
                    //            }

                    //            AStableTotal += AmountStable[n];
                    //        }


                    //        // Percentage of total material needed for each cell
                    //        for (n = 0; n < HeightDiff.Length - 1; n++)
                    //        {
                    //            PercentAStable[n] = ((AmountStable[n] / AStableTotal) * 100);

                    //            if (double.IsNaN(PercentAStable[n]) || HeightDiff[n] == 0)
                    //            {
                    //                PercentAStable[n] = 0;
                    //            }
                    //        }

                    //        // How much material is avaialble to move?
                    //        HighestIndex = Array.IndexOf(HeightDiff, (HeightDiff.Max()));           //Using Height not values incase on is higher than x
                    //        AmountAvailable = HeightDiff[HighestIndex] / 2;


                    //        // Give each cell 50% of it's percentage of what's availabe - but be careful that its not more than it needs                      
                    //        for (n = 0; n < HeightDiff.Length - 1; n++)
                    //        {
                    //            Change[n] = (((PercentAStable[n] / 100) * AmountAvailable));

                    //            if (Change[n] > AmountStable[n])
                    //            {
                    //                Change[n] = AmountStable[n];
                    //            }

                    //            Count += Change[n];
                    //        }

                    //        SedimentChange[X[i], Y[i]] -= Count;             // Cell x

                    //        SedimentChange[X[i], Y[i + 1]] += (Change[0]);   // Top                        
                    //        SedimentChange[X[i + 1], Y[i]] += (Change[1]);   // Right
                    //        SedimentChange[X[i], Y[i - 1]] += (Change[2]);   // Bottom
                    //        SedimentChange[X[i - 1], Y[i]] += (Change[3]);   // left                         

                    //        AStableTotal = 0;
                    //    }
                    //}

                    //// Whole domain - Loop through the array and apply diffusion
                    //else
                    //{
                    for (x = 1; x < pbEnd - 1; x++)
                    {
                        for (y = 1; y < ymax - 1; y++)
                        {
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
                                Change[n] = (((PercentAStable[n] / 100) * AmountAvailable));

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
                        }
                    }
                }
                DepthElevation();
        }

        ///
        /// AdjustShore 1234 - exponentially decay amount of material in each block - problem, each block isn't the same size.
        /// AdjustShore_Part2 - reduce by % at each block (try 10%, 20%)
        /// AdjustShore
        ///
        void AdjustShore_1234(int i)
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

            double DeltaArea;       // Holds change in area for cell (m^2)


            if (FlowThroughCell[i] == 'L')
            {
                VolumeIn[i] = ActualVolumeAcross[i];
                VolumeOut[i] = ActualVolumeAcross[i - 1];
            }
            if (FlowThroughCell[i] == 'C')
            {
                VolumeIn[i] = ActualVolumeAcross[i];
                VolumeOut[i] = -ActualVolumeAcross[i - 1];
            }
            if (FlowThroughCell[i] == 'D')
            {
                VolumeIn[i] = -ActualVolumeAcross[i - 1];
                VolumeOut[i] = ActualVolumeAcross[i];
            }
            if (FlowThroughCell[i] == 'R')
            {
                VolumeIn[i] = ActualVolumeAcross[i - 1];
                VolumeOut[i] = ActualVolumeAcross[i];
            }

            DeltaArea = ((VolumeIn[i] - VolumeOut[i]) / 100);
            //Volume[X[i], Y[i]] += DeltaArea;
            //DeltaArea = (VolumeIn[i] - VolumeOut[i]);

            //StreamWriter Volsout = File.AppendText("OUTPUT_FILES/Vols2.out");
            //Volsout.Write(X[i] + " " + Y[i] + " " + DeltaArea + " " + counter + Environment.NewLine);
            //Volsout.Close();

            //DeltaArea = ((VolumeIn[i] - VolumeOut[i]) / numCells[i]) / 100;


            //string DeltaAreaFile = "OUTPUT_FILES/DeltaArea.out";

            //if (counter == 0)
            //{
            //    StreamWriter DeltaAreaSW = new StreamWriter(DeltaAreaFile);
            //    DeltaAreaSW.WriteLine(counter + " " + X[i] + " " + Y[i] + DeltaArea);
            //    DeltaAreaSW.Close();
            //}
            //else
            //{
            //    StreamWriter DeltaAreaSW = File.AppendText(DeltaAreaFile);
            //    DeltaAreaSW.WriteLine(counter + " " + X[i] + " " + Y[i] + DeltaArea);
            //    DeltaAreaSW.Close();
            //}

            //if (numCells[i] < 20)
            //{
            //    if (DeltaArea != 0)
            //    {
            //        DeltaArea = DeltaArea/100;
            //    }
            //}

            if (DeltaArea != 0)
            {

                double firstDeltaArea = DeltaArea / (9000 / CellWidth); //numCells[i];

                double[] block_Count = new double[200];
                double blockCount = 0;
                int blocks = 0;

                Array.Clear(block_Count, 0, block_Count.Length);

                block_Count[0] = 0;

                if (double.IsInfinity(TElevationDomain[X[i], Y[i]]) || double.IsNegativeInfinity(TElevationDomain[X[i], Y[i]]))
                { }


                // if numcells[i] is smaller than this number, the material will be shared between cells and block diffusion will occur
                if (numCells[i] <= 20)
                {
                    // 
                    // Direction = 1
                    //
                    if (direction[i] == 1)
                    {
                        int a = 0;
                        int j = 1;

                        // If current cell is above the water, move to the next cell
                        if (AboveWater[X[i], Y[i]] == 1)
                        {
                            a = 1;
                        }

                        if (numCells[i] - a <= 0)
                        {
                            firstDeltaArea = 0;
                        }
                        else
                        {
                            firstDeltaArea /= numCells[i] - a;
                        }

                        int Count_1 = numCells[i] - a;
                        double leftovers = 0;

                        int z = a;
                        // Give equal amount to the row of original numcells[i]
                        for (int aa = a; aa < numCells[i]; aa++)
                        {
                            if (Y[i] + aa > ymax - 1 || Y[i] + aa < 0)
                            {
                                // ingnore cell
                                leftovers += Math.Abs(firstDeltaArea);
                                goto get_out_1;
                            }
                            if (X[i] < 0 || X[i] > pbEnd - 1)
                            {
                                int stop = 1;
                            }
                            if (AboveWater[X[i], Y[i] + aa] == 0)
                            {
                                Volume[X[i], Y[i] + aa] += firstDeltaArea;
                            }
                            else
                            {
                                leftovers += Math.Abs(firstDeltaArea);
                            }
                        get_out_1:
                            z++;
                        }

                        // how many blocks until we reach 80ish cells?
                        for (blocks = 0; Count_1 < 80; blocks++)
                        {
                            int xHolder = X[i] + blocks + 1;
                            int yHolder = Y[i] + numCells[i] - a;
                            int c, d, e, f, g, h;

                            h = 0;

                            // Right side - top half
                            for (c = 0; c <= (blocks + 1); c++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_1;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }

                            y_out_1:
                                blockCount++;
                            }

                            yHolder = yHolder + h - 1;
                            h = 1;

                            // Top Side
                            for (d = 1; d <= ((blocks + 1) * 2); d++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_2;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }

                            y_out_2:
                                blockCount++;
                            }

                            xHolder = xHolder - h + 1;
                            h = 1;

                            // Left Side 
                            for (e = 1; e < (((blocks + 1) * 2) + numCells[i] - a); e++)
                            {
                                if (yHolder - h > ymax - 1 || yHolder - h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_3;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder - h] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }

                            y_out_3:
                                blockCount++;
                            }

                            yHolder = yHolder - h + 1;
                            h = 1;

                            // Bottom Side
                            for (f = 1; f <= (blocks + 1) * 2; f++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_4;
                                }
                                if (xHolder + h < 0 || xHolder + h > pbEnd - 1)
                                {
                                    if (xHolder + h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder + h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder + h, yHolder] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }

                            y_out_4:
                                blockCount++;
                            }

                            xHolder = xHolder + h - 1;
                            h = 1;

                            // Right Side - Bottom part
                            for (g = 1; g <= blocks + 1 + (numCells[i] - a) - 2; g++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_5;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_5:
                                blockCount++;
                            }

                            block_Count[j] = blockCount;
                            blockCount++;
                            j++;
                        }



                        //How many blocks? How much for each block?
                        int posNeg;
                        if ((DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers) < 0)
                        {
                            posNeg = -1;
                        }
                        else
                        {
                            posNeg = 1;
                        }

                        double extraDeltaArea = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);           // How much material do we have?
                        double totalDeltaArea = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);           // Keep tracks of little bits that are left.
                        double A = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);                        // End Amount
                        double P = 1;                                                                                           // Start Amount
                        double t = blocks;                                                                                      // time

                        //double decayRate = Math.Log(A / P) / t;                                                                 // r, decay rate
                        double decayRate = (Math.Log(A / P)) / t;


                        int emptyflag = 0;
                        blockCount = 0;
                        j = 0;

                        // Now give those active cells some material
                        for (blocks = 0; (totalDeltaArea > 0) && (emptyflag == 0); blocks++)
                        {
                            int xHolder = X[i] + blocks + 1;
                            int yHolder = Y[i] + numCells[i] - a;
                            int c, d, e, f, g, h;

                            j++;
                            h = 0;


                            if (blocks <= t)
                            {
                                //extraDeltaArea = Math.Abs(((totalDeltaArea * decayRate) / 5) / numCells[i]);
                                extraDeltaArea = Math.Abs((totalDeltaArea * decayRate) / numCells[i]);
                            }


                            if (extraDeltaArea == 0)
                            {
                                extraDeltaArea = totalDeltaArea;
                            }

                            if ((double.IsInfinity(extraDeltaArea)) || (double.IsNegativeInfinity(extraDeltaArea)))
                            { }

                            // Right side - top half
                            for (c = 0; c <= (blocks + 1); c++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_1a;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder, yHolder + h] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder, yHolder + h] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_1a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            yHolder = yHolder + h - 1;
                            h = 1;

                            // Top Side
                            for (d = 1; d <= ((blocks + 1) * 2); d++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_2a;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder - h, yHolder] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder - h, yHolder] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_2a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            xHolder = xHolder - h + 1;
                            h = 1;

                            // Left Side 
                            for (e = 1; e < (((blocks + 1) * 2) + numCells[i] - a); e++)
                            {
                                if (yHolder - h > ymax - 1 || yHolder - h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_3a;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder - h] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder, yHolder - h] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder, yHolder - h] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_3a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            yHolder = yHolder - h + 1;
                            h = 1;

                            // Bottom Side
                            for (f = 1; f <= (blocks + 1) * 2; f++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_4a;
                                }
                                if (xHolder + h < 0 || xHolder + h > pbEnd - 1)
                                {
                                    if (xHolder + h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder + h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder + h, yHolder] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder + h, yHolder] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder + h, yHolder] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_4a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            xHolder = xHolder + h - 1;
                            h = 1;

                            // Right Side - Bottom part
                            for (g = 1; g <= blocks + 1 + (numCells[i] - a) - 2; g++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_5a;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder, yHolder + h] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder, yHolder + h] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                            y_out_5a:
                                blockCount++;
                            }
                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }
                        }
                    }


                    // 
                    // Direction = 5
                    //
                    else if (direction[i] == 5)
                    {
                        int a = 0;
                        int j = 1;

                        // If current cell is above the water, move to the next cell
                        if (AboveWater[X[i], Y[i]] == 1)
                        {
                            a = 1;
                        }

                        if (numCells[i] - a <= 0)
                        {
                            firstDeltaArea = 0;
                        }
                        else
                        {
                            firstDeltaArea /= numCells[i] - a;
                        }

                        int Count_1 = numCells[i] - a;

                        double leftovers = 0;

                        int z = a;
                        // Give equal amount to the row of original numcells[i]
                        for (int aa = a; aa < numCells[i]; aa++)
                        {
                            if (Y[i] - aa > ymax - 1 || Y[i] - aa < 0)
                            {
                                // ingnore cell
                                leftovers += Math.Abs(firstDeltaArea);
                                goto get_out_2;
                            }
                            if (X[i] < 0 || X[i] > pbEnd - 1)
                            {
                                int stop = 1;
                            }
                            if (AboveWater[X[i], Y[i] - aa] == 0)
                            {
                                Volume[X[i], Y[i] - aa] += firstDeltaArea;
                            }
                            else
                            {
                                leftovers += Math.Abs(firstDeltaArea);
                            }
                        get_out_2:
                            z++;
                        }

                        blockCount = 0;

                        // how many blocks until we reach 80ish cells?
                        for (blocks = 0; Count_1 < 80; blocks++)
                        {
                            int xHolder = X[i] + blocks + 1;
                            int yHolder = Y[i] - a;
                            int c, d, e, f, g, h;

                            h = 0;

                            // Right side - top half
                            for (c = 0; c <= (blocks + 1); c++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_6;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_6:
                                blockCount++;
                            }

                            yHolder = yHolder + h - 1;
                            h = 1;

                            // Top Side
                            for (d = 1; d <= ((blocks + 1) * 2); d++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_7;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_7:
                                blockCount++;
                            }

                            xHolder = xHolder - h + 1;
                            h = 1;

                            // Left Side 
                            for (e = 1; e < (((blocks + 1) * 2) + numCells[i] - a); e++)
                            {
                                if (yHolder - h > ymax - 1 || yHolder - h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_8;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder - h] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_8:
                                blockCount++;
                            }

                            yHolder = yHolder - h + 1;
                            h = 1;

                            // Bottom Side
                            for (f = 1; f <= (blocks + 1) * 2; f++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_9;
                                }
                                if (xHolder + h < 0 || xHolder + h > pbEnd - 1)
                                {
                                    if (xHolder + h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder + h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder + h, yHolder] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_9:
                                blockCount++;
                            }

                            xHolder = xHolder + h - 1;
                            h = 1;

                            // Right Side - Bottom part
                            for (g = 1; g <= blocks + 1 + (numCells[i] - a) - 2; g++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_10;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_10:
                                blockCount++;
                            }

                            block_Count[j] = blockCount;
                            blockCount++;
                            j++;
                        }



                        //How many blocks? How much for each block?
                        int posNeg;
                        if ((DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers) < 0)
                        {
                            posNeg = -1;
                        }
                        else
                        {
                            posNeg = 1;
                        }

                        double extraDeltaArea = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);           // How much material do we have?
                        double totalDeltaArea = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);           // Keep tracks of little bits that are left.
                        double A = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);                        // End Amount
                        double P = 1;                                                                                           // Start Amount
                        double t = blocks;                                                                                      // time

                        double decayRate = (Math.Log(A / P)) / t;                                                               // r, decay rate

                        int emptyflag = 0;
                        j = 0;
                        blockCount = 0;

                        // Now give those active cells some material
                        for (blocks = 0; (totalDeltaArea > 0) && (emptyflag == 0); blocks++)
                        {
                            int xHolder = X[i] + blocks + 1;
                            int yHolder = Y[i] - a;
                            int c, d, e, f, g, h;
                            h = 0;
                            j++;

                            if (blocks <= t)
                            {
                                //extraDeltaArea = Math.Abs(((totalDeltaArea * decayRate) / 5) / numCells[i]);
                                extraDeltaArea = Math.Abs((totalDeltaArea * decayRate) / numCells[i]);
                            }

                            if (extraDeltaArea == 0)
                            {
                                extraDeltaArea = totalDeltaArea;
                            }

                            if ((double.IsInfinity(extraDeltaArea)) || (double.IsNegativeInfinity(extraDeltaArea)))
                            { }

                            // Right side - top half
                            for (c = 0; c <= (blocks + 1); c++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_6a;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder, yHolder + h] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder, yHolder + h] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_6a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            yHolder = yHolder + h - 1;
                            h = 1;

                            // Top Side
                            for (d = 1; d <= ((blocks + 1) * 2); d++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_7a;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder - h, yHolder] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder - h, yHolder] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }

                            y_out_7a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            xHolder = xHolder - h + 1;
                            h = 1;

                            // Left Side 
                            for (e = 1; e < (((blocks + 1) * 2) + numCells[i] - a); e++)
                            {
                                if (yHolder - h > ymax - 1 || yHolder - h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_8a;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder - h] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder, yHolder - h] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder, yHolder - e] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_8a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            yHolder = yHolder - h + 1;
                            h = 1;

                            // Bottom Side
                            for (f = 1; f <= (blocks + 1) * 2; f++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_9a;
                                }
                                if (xHolder + h < 0 || xHolder + h > pbEnd - 1)
                                {
                                    if (xHolder + h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder + h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder + h, yHolder] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder + h, yHolder] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder + h, yHolder] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_9a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            xHolder = xHolder + h - 1;
                            h = 1;

                            // Right Side - Bottom part
                            for (g = 1; g <= blocks + 1 + (numCells[i] - a) - 2; g++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_10a;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder, yHolder + h] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder, yHolder + h] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_10a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }
                        }
                    }

                    // 
                    // Direction = 3
                    //
                    else if (direction[i] == 3)
                    {
                        int a = 0;
                        int j = 1;
                        double leftovers = 0;

                        // If current cell is above the water, move to the next cell
                        if (AboveWater[X[i], Y[i]] == 1)
                        {
                            a = 1;
                        }

                        if (numCells[i] - a <= 0)
                        {
                            firstDeltaArea = 0;
                        }
                        else
                        {
                            firstDeltaArea /= numCells[i] - a;
                        }

                        int Count_1 = numCells[i] - a;

                        int z = a;
                        // Give equal amount to the row of original numcells[i]
                        for (int aa = a; aa < numCells[i]; aa++)
                        {
                            if (Y[i] > ymax - 1 || Y[i] < 0)
                            {
                                // ingnore cell
                                leftovers += Math.Abs(firstDeltaArea);
                                goto get_out_3;
                            }
                            if (X[i] + z < 0 || X[i] + z > pbEnd - 1)
                            {
                                if (X[i] + z < 0)
                                {
                                    z = pbEnd - 1;
                                }
                                else if (X[i] + z > pbEnd - 1)
                                {
                                    z = 0;
                                }
                            }
                            if (AboveWater[X[i] + z, Y[i]] == 0)
                            {
                                Volume[X[i] + z, Y[i]] += firstDeltaArea;
                            }
                            else
                            {
                                leftovers += Math.Abs(firstDeltaArea);
                            }
                        get_out_3:
                            z++;
                        }

                        // how many blocks until we reach 80ish cells?
                        for (blocks = 0; Count_1 < 80; blocks++)
                        {
                            int xHolder = X[i] + numCells[i] - a;
                            int yHolder = Y[i] + blocks + 1;

                            int c, d, e, f, g, h;

                            h = 1;

                            // Top side - Left half
                            for (c = 0; c < ((blocks + 1) + numCells[i] - a - 1); c++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_11;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_11:
                                blockCount++;
                            }

                            xHolder = xHolder - h + 1;
                            h = 1;

                            // Left Side
                            for (d = 1; d <= (blocks + 1) * 2; d++)
                            {
                                if (yHolder - h > ymax - 1 || yHolder - h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_12;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder - h] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_12:
                                blockCount++;
                            }

                            yHolder = yHolder - h + 1;
                            h = 1;

                            // Bottom Side 
                            for (e = 1; e < (((blocks + 1) * 2) + numCells[i] - a); e++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_13;
                                }
                                if (xHolder + h < 0 || xHolder + h > pbEnd - 1)
                                {
                                    if (xHolder + h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder + h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder + h, yHolder] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_13:
                                blockCount++;
                            }

                            xHolder = xHolder + h - 1;
                            h = 1;

                            // Right Side
                            for (f = 1; f <= (blocks + 1) * 2; f++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_14;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_14:
                                blockCount++;
                            }

                            yHolder = yHolder + h - 1;
                            h = 1;

                            // Top Side - Right part
                            for (g = 1; g <= blocks + 1; g++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_15;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_15:
                                blockCount++;
                            }

                            block_Count[j] = blockCount;
                            blockCount++;
                            j++;
                        }


                        //How many blocks? How much for each block?
                        int posNeg;
                        if ((DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers) < 0)
                        {
                            posNeg = -1;
                        }
                        else
                        {
                            posNeg = 1;
                        }

                        double extraDeltaArea = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);           // How much material do we have?
                        double totalDeltaArea = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);           // Keep tracks of little bits that are left.
                        double A = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);                        // End Amount
                        double P = 1;                                                                                           // Start Amount
                        double t = blocks;                                                                                      // time

                        double decayRate = (Math.Log(A / P)) / t;                                                               // r, decay rate

                        int emptyflag = 0;
                        j = 0;

                        // Now give those active cells some material
                        for (blocks = 0; (totalDeltaArea > 0) && (emptyflag == 0); blocks++)
                        {
                            int xHolder = X[i] + numCells[i] - a;
                            int yHolder = Y[i] + blocks + 1;
                            int c, d, e, f, g, h;

                            j++;

                            if (blocks <= t)
                            {
                                //extraDeltaArea = Math.Abs(((totalDeltaArea * decayRate) / 5) / numCells[i]);
                                extraDeltaArea = Math.Abs((totalDeltaArea * decayRate) / numCells[i]);
                            }

                            if (extraDeltaArea == 0)
                            {
                                extraDeltaArea = totalDeltaArea;
                            }

                            if ((double.IsInfinity(extraDeltaArea)) || (double.IsNegativeInfinity(extraDeltaArea)))
                            { }

                            h = 1;

                            // Top side - Left half
                            for (c = 0; c < ((blocks + 1) + numCells[i] - a - 1); c++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_11a;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder - h, yHolder] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder - h, yHolder] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_11a:
                                blockCount++;
                            }

                            xHolder = xHolder - h + 1;
                            h = 1;

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            // Left Side
                            for (d = 1; d <= (blocks + 1) * 2; d++)
                            {
                                if (yHolder - h > ymax - 1 || yHolder - h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_12a;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder - h] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder, yHolder - h] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder, yHolder - h] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_12a:
                                blockCount++;
                            }

                            yHolder = yHolder - h + 1;
                            h = 1;

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }


                            // Bottom Side 
                            for (e = 1; e < (((blocks + 1) * 2) + numCells[i] - a); e++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_13a;
                                }
                                if (xHolder + h < 0 || xHolder + h > pbEnd - 1)
                                {
                                    if (xHolder + h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder + h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder + h, yHolder] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder + h, yHolder] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder + h, yHolder] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_13a:
                                blockCount++;
                            }

                            xHolder = xHolder + h - 1;
                            h = 1;

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            // Right Side
                            for (f = 1; f <= (blocks + 1) * 2; f++)
                            {
                                if (counter == 6)
                                {
                                    int stop = 1;
                                }
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_14a;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder, yHolder + h] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder, yHolder + h] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_14a:
                                blockCount++;
                            }

                            yHolder = yHolder + h - 1;
                            h = 1;

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }


                            // Top Side - Right part
                            for (g = 1; g <= blocks + 1; g++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_15a;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder - h, yHolder] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder - h, yHolder] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_15a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }
                        }
                    }
                    // 
                    // Direction = 7
                    //
                    else if (direction[i] == 7)
                    {
                        int a = 0;
                        int j = 1;
                        double leftovers = 0;

                        // If current cell is above the water, move to the next cell
                        if (AboveWater[X[i], Y[i]] == 1)
                        {
                            a = 1;
                        }

                        if (numCells[i] - a <= 0)
                        {
                            firstDeltaArea = 0;
                        }
                        else
                        {
                            firstDeltaArea /= numCells[i] - a;
                        }

                        int Count_1 = numCells[i] - a;

                        int z = a;

                        // Give equal amount to the row of original numcells[i]
                        for (int aa = a; aa < numCells[i]; aa++)
                        {
                            if (Y[i] > ymax - 1 || Y[i] < 0)
                            {
                                // ingnore cell
                                leftovers += Math.Abs(firstDeltaArea);
                                goto get_out_4;
                            }
                            if (X[i] - z < 0 || X[i] - z > pbEnd - 1)
                            {
                                if (X[i] - z < 0)
                                {
                                    z = pbEnd - 1;
                                }
                                else if (X[i] - z > pbEnd - 1)
                                {
                                    z = 0;
                                }
                            }
                            if (AboveWater[X[i] - z, Y[i]] == 0)
                            {
                                Volume[X[i] - z, Y[i]] += firstDeltaArea;
                            }
                            else
                            {
                                leftovers += Math.Abs(firstDeltaArea);
                            }
                        get_out_4:
                            z++;
                        }



                        // how many blocks until we reach 80ish cells?
                        for (blocks = 0; Count_1 < 80; blocks++)
                        {
                            int xHolder = X[i] - a;
                            int yHolder = Y[i] + blocks + 1;

                            int c, d, e, f, g, h;

                            h = 0;

                            // Top side - Left half
                            for (c = 0; c < ((blocks + 1) + numCells[i] - a - 1); c++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_11;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_11:
                                blockCount++;
                            }

                            xHolder = xHolder - h + 1;
                            h = 1;

                            // Left Side
                            for (d = 1; d <= (blocks + 1) * 2; d++)
                            {
                                if (yHolder - h > ymax - 1 || yHolder - h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_12;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder - h] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_12:
                                blockCount++;
                            }

                            yHolder = yHolder - h + 1;
                            h = 1;

                            // Bottom Side 
                            for (e = 1; e < (((blocks + 1) * 2) + numCells[i] - a); e++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_13;
                                }
                                if (xHolder + h < 0 || xHolder + h > pbEnd - 1)
                                {
                                    if (xHolder + h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder + h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder + h, yHolder] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_13:
                                blockCount++;
                            }

                            xHolder = xHolder + h - 1;
                            h = 1;

                            // Right Side
                            for (f = 1; f <= (blocks + 1) * 2; f++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_14;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_14:
                                blockCount++;
                            }

                            yHolder = yHolder + h - 1;
                            h = 1;

                            // Top Side - Right part
                            for (g = 1; g <= blocks + 1; g++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_15;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    Count_1++;
                                    h++;
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_15:
                                blockCount++;
                            }

                            block_Count[j] = blockCount;
                            blockCount++;
                            j++;
                        }



                        //How many blocks? How much for each block?
                        int posNeg;
                        if ((DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers) < 0)
                        {
                            posNeg = -1;
                        }
                        else
                        {
                            posNeg = 1;
                        }

                        double extraDeltaArea = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);                   // How much material do we have?
                        double totalDeltaArea = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);                   // Keep tracks of little bits that are left.
                        double A = Math.Abs(DeltaArea - (firstDeltaArea * numCells[i] - a) + leftovers);                                // End Amount
                        double P = 1;                                                                                                   // Start Amount
                        double t = blocks;                                                                                              // time

                        double decayRate = (Math.Log(A / P)) / t;                                                                       // r, decay rate

                        if (counter == 555 && i == 119)
                        { }

                        int emptyflag = 0;
                        j = 0;



                        // Now give those active cells some material
                        for (blocks = 0; (totalDeltaArea > 0) && (emptyflag == 0); blocks++)
                        {
                            int xHolder = X[i] - a;
                            int yHolder = Y[i] + blocks + 1;
                            int c, d, e, f, g, h;

                            j++;

                            if (blocks <= t)
                            {
                                //extraDeltaArea = Math.Abs(((totalDeltaArea * decayRate) / 5) / numCells[i]);
                                extraDeltaArea = Math.Abs((totalDeltaArea * decayRate) / numCells[i]);
                            }

                            if (extraDeltaArea == 0)
                            {
                                extraDeltaArea = totalDeltaArea;
                            }

                            if ((double.IsInfinity(extraDeltaArea)) || (double.IsNegativeInfinity(extraDeltaArea)))
                            { }

                            h = 0;

                            // Top side - Left half
                            for (c = 0; c < ((blocks + 1) + numCells[i] - a - 1); c++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_11a;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder - h, yHolder] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder - h, yHolder] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_11a:
                                blockCount++;
                            }

                            xHolder = xHolder - h + 1;
                            h = 1;

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            // Left Side
                            for (d = 1; d <= (blocks + 1) * 2; d++)
                            {
                                if (yHolder - h > ymax - 1 || yHolder - h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_12a;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder - h] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder, yHolder - h] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder, yHolder - h] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_12a:
                                blockCount++;
                            }

                            yHolder = yHolder - h + 1;
                            h = 1;

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }


                            // Bottom Side 
                            for (e = 1; e < (((blocks + 1) * 2) + numCells[i] - a); e++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_13a;
                                }
                                if (xHolder + h < 0 || xHolder + h > pbEnd - 1)
                                {
                                    if (xHolder + h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder + h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder + h, yHolder] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder + h, yHolder] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder + h, yHolder] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_13a:
                                blockCount++;
                            }

                            xHolder = xHolder + h - 1;
                            h = 1;

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }

                            // Right Side
                            for (f = 1; f <= (blocks + 1) * 2; f++)
                            {
                                if (yHolder + h > ymax - 1 || yHolder + h < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_14a;
                                }
                                if (xHolder < 0 || xHolder > pbEnd - 1)
                                {
                                    if (xHolder < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                }
                                if (AboveWater[xHolder, yHolder + h] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder, yHolder + h] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder, yHolder + h] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_14a:
                                blockCount++;
                            }

                            yHolder = yHolder + h - 1;
                            h = 1;

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }


                            // Top Side - Right part
                            for (g = 1; g <= blocks + 1; g++)
                            {
                                if (yHolder > ymax - 1 || yHolder < 0)
                                {
                                    // ingnore cell
                                    h++;
                                    goto y_out_15a;
                                }
                                if (xHolder - h < 0 || xHolder - h > pbEnd - 1)
                                {
                                    if (xHolder - h < 0)
                                    {
                                        xHolder = pbEnd - 1;
                                    }
                                    else if (xHolder - h > pbEnd - 1)
                                    {
                                        xHolder = 0;
                                    }
                                    h = 0;
                                }
                                if (AboveWater[xHolder - h, yHolder] == 0)
                                {
                                    if (totalDeltaArea <= extraDeltaArea)
                                    {
                                        Volume[xHolder - h, yHolder] += totalDeltaArea * posNeg;
                                        totalDeltaArea = 0;
                                        emptyflag = 1;
                                        h++;
                                        break;
                                    }
                                    else
                                    {
                                        Volume[xHolder - h, yHolder] += extraDeltaArea * posNeg;
                                        totalDeltaArea -= extraDeltaArea;
                                        h++;
                                    }
                                }
                                else
                                {
                                    h++;
                                }
                            y_out_15a:
                                blockCount++;
                            }

                            if (totalDeltaArea <= 0)
                            {
                                emptyflag = 1;
                                break;
                            }
                        }
                    }
                }



                else if (DeltaArea > 0 && numCells[i] > 20)
                {
                    if (AboveWater[X[i], Y[i]] == 1)
                    {
                        if (direction[i] == 1)
                        {
                            Volume[X[i], Y[i] + 1] += firstDeltaArea;
                            //Y[i] = Y[i] + 1;
                        }
                        else if (direction[i] == 2)
                        {
                            Volume[X[i] + 1, Y[i] + 1] += firstDeltaArea;
                            //X[i] = X[i] + 1;
                        }
                        else if (direction[i] == 3)
                        {
                            Volume[X[i] + 1, Y[i]] += firstDeltaArea;
                            //X[i] = X[i] + 1;
                        }
                        else if (direction[i] == 4)
                        {
                            Volume[X[i] + 1, Y[i] - 1] += firstDeltaArea;
                            //X[i] = X[i] + 1; 
                            //Y[i] = Y[i] - 1;
                        }
                        else if (direction[i] == 5)
                        {
                            Volume[X[i], Y[i] - 1] += firstDeltaArea;
                            //Y[i] = Y[i] - 1;
                        }
                        else if (direction[i] == 6)
                        {
                            Volume[X[i] - 1, Y[i] - 1] += firstDeltaArea;
                            //X[i] = X[i] - 1;
                            //Y[i] = Y[i] - 1;
                        }
                        else if (direction[i] == 7)
                        {
                            Volume[X[i] - 1, Y[i]] += firstDeltaArea;
                            //X[i] = X[i] - 1;
                        }
                        else if (direction[i] == 8)
                        {
                            Volume[X[i] - 1, Y[i] + 1] += firstDeltaArea;
                            //Y[i] = Y[i] + 1;
                            //X[i] = X[i] - 1;
                        }
                        //Volume[X[i], Y[i]] += 0;
                        numCells[i]--;
                    }
                    else
                    {
                        Volume[X[i], Y[i]] += firstDeltaArea;
                        numCells[i]--;
                    }

                    int xHolder;
                    int s = 0;

                    double extraDeltaArea = DeltaArea - firstDeltaArea;         // How much material do we have?
                    double totalDeltaArea = DeltaArea - firstDeltaArea;         // Keep tracks of little bits that are left.
                    double A = DeltaArea - firstDeltaArea;                      // End Amount
                    double P = 1;                                               // Start Amount
                    double t = numCells[i];                                     // time

                    if (numCells[i] <= 0)
                    {
                        numCells[i] = 1;
                        t = 1;
                    }

                    double decayRate = Math.Log(A / P) / t;     // r, decay rate


                    if (direction[i] == 1)  // Up
                    {
                        for (int j = 0; j < numCells[i]; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (j == numCells[i] - 1)
                            {
                                Volume[X[i], Y[i] + j] += totalDeltaArea;
                            }
                            else
                            {
                                Volume[X[i], Y[i] + j] += extraDeltaArea;
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 3)  // Right
                    {
                        xHolder = X[i];

                        for (int j = 0; j < numCells[i]; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (xHolder + s > pbEnd - 1)
                            {
                                xHolder = 0;
                                s = 0;
                            }
                            if (j == numCells[i] - 1)
                            {
                                Volume[xHolder + s, Y[i]] += totalDeltaArea;
                                s++;
                            }
                            else
                            {
                                Volume[xHolder + s, Y[i]] += extraDeltaArea;
                                s++;
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 5)  // Bottom
                    {
                        for (int j = 0; j < numCells[i]; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (j == numCells[i] - 1)
                            {
                                Volume[X[i], Y[i] - j] += totalDeltaArea;
                            }
                            else
                            {
                                Volume[X[i], Y[i] - j] += extraDeltaArea;
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 7)  // Left
                    {
                        xHolder = X[i];

                        for (int j = 0; j < numCells[i]; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (xHolder - s < 0)
                            {
                                xHolder = pbEnd - 1;
                                s = 0;
                            }

                            if (j == numCells[i] - 1)
                            {
                                Volume[xHolder - s, Y[i]] += totalDeltaArea;
                            }
                            else
                            {
                                Volume[xHolder - s, Y[i]] += extraDeltaArea;
                                s++;
                            }

                            totalDeltaArea -= extraDeltaArea;
                        }
                    }





                    //    int CellCount = 0;
                    //    int xHolder;

                    //    int s = 0;

                    //    // How many cells out does the slope extend (only to a dip in the coastline)
                    //    if (direction[i] == 1)  // Top
                    //    {
                    //        for (CellCount = 0; CellCount < numCells[i]; CellCount++)
                    //        {
                    //            Volume[X[i], Y[i] + s] += DeltaArea;
                    //            s++;
                    //        }
                    //    }
                    //    else if (direction[i] == 2)  // Top Right
                    //    {
                    //        for (CellCount = 0; CellCount < numCells[i]; CellCount++)
                    //        {
                    //            Volume[X[i] + s, Y[i] + s] += DeltaArea;
                    //            s++;
                    //        }
                    //    }
                    //    else if (direction[i] == 3)  // Right
                    //    {
                    //        xHolder = X[i];

                    //        //if (AboveWater[xHolder + 1, Y[i]] == 1)
                    //        //{
                    //        //    Y[i] = Y[i] + 1;
                    //        //}

                    //        for (CellCount = 0; CellCount < numCells[i]; CellCount++)
                    //        {
                    //            if (xHolder + s > pbEnd - 1)
                    //            {
                    //                xHolder = 0;
                    //                s = 0;
                    //                Volume[xHolder + s, Y[i]] += DeltaArea;
                    //                s++;
                    //            }
                    //            else
                    //            {
                    //                Volume[xHolder + s, Y[i]] += DeltaArea;
                    //                s++;
                    //            }
                    //        }
                    //    }
                    //    else if (direction[i] == 4)  // Bottom Right
                    //    {
                    //        for (CellCount = 0; CellCount < numCells[i]; CellCount++)
                    //        {
                    //            Volume[X[i] + s, Y[i] - s] += DeltaArea;
                    //            s++;
                    //        }
                    //    }
                    //    else if (direction[i] == 5)  // Bottom
                    //    {
                    //        for (CellCount = 0; CellCount < numCells[i]; CellCount++)
                    //        {
                    //            Volume[X[i], Y[i] - s] += DeltaArea;
                    //            s++;
                    //        }
                    //    }
                    //    else if (direction[i] == 6)  // Bottom Left
                    //    {
                    //        for (CellCount = 0; CellCount < numCells[i]; CellCount++)
                    //        {
                    //            Volume[X[i] - s, Y[i] - s] += DeltaArea;
                    //            s++;
                    //        }
                    //    }
                    //    else if (direction[i] == 7)  // Left
                    //    {
                    //        xHolder = X[i];

                    //        //if (AboveWater[xHolder - 1, Y[i]] == 1)
                    //        //{
                    //        //    Y[i] = Y[i] + 1;
                    //        //}

                    //        for (CellCount = 0; CellCount < numCells[i]; CellCount++)
                    //        {
                    //            if (xHolder - s < 0)
                    //            {
                    //                xHolder = pbEnd - 1;
                    //                s = 0;
                    //                Volume[xHolder - s, Y[i]] += DeltaArea;
                    //                s++;
                    //            }
                    //            else
                    //            {
                    //                Volume[xHolder - s, Y[i]] += DeltaArea;
                    //                s++;
                    //            }
                    //        }
                    //    }
                    //    else if (direction[i] == 8)  // Top Left
                    //    {
                    //        for (CellCount = 0; CellCount < numCells[i]; CellCount++)
                    //        {
                    //            Volume[X[i] - s, Y[i] + s] += DeltaArea;
                    //            s++;
                    //        }
                    //    }
                }


                else if (DeltaArea < 0 && numCells[i] > 20)
                {
                    Volume[X[i], Y[i]] += firstDeltaArea;
                    numCells[i]--;

                    int xHolder;
                    int s = 0;

                    double extraDeltaArea = Math.Abs(DeltaArea - firstDeltaArea);           // How much material do we have?
                    double totalDeltaArea = Math.Abs(DeltaArea - firstDeltaArea);           // Keep tracks of little bits that are left.
                    double A = Math.Abs(DeltaArea - firstDeltaArea);                        // End Amount
                    double P = 1;                                                           // Start Amount
                    double t = numCells[i];                                                 // time

                    if (numCells[i] <= 0)
                    {
                        numCells[i] = 1;
                        t = 1;
                    }

                    double decayRate = Math.Log(A / P) / t;     // r, decay rate

                    if (direction[i] == 1)  // Up
                    {
                        for (int j = 0; j < numCells[i]; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (j == numCells[i] - 1)
                            {
                                Volume[X[i], Y[i] + j] -= extraDeltaArea;
                            }
                            else
                            {
                                Volume[X[i], Y[i] + j] -= extraDeltaArea;
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 3)  // Right
                    {
                        xHolder = X[i];

                        for (int j = 0; j < numCells[i]; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (xHolder + s > pbEnd - 1)
                            {
                                xHolder = 0;
                                s = 0;
                            }
                            if (j == numCells[i] - 1)
                            {
                                Volume[xHolder + s, Y[i]] -= totalDeltaArea;
                                s++;
                            }
                            else
                            {
                                Volume[xHolder + s, Y[i]] -= extraDeltaArea;
                                s++;
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 5)  // Bottom
                    {
                        for (int j = 0; j < numCells[i]; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (j == numCells[i] - 1)
                            {
                                Volume[X[i], Y[i] - j] -= totalDeltaArea;
                            }
                            else
                            {
                                Volume[X[i], Y[i] - j] -= extraDeltaArea;
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 7)  // Left
                    {
                        xHolder = X[i];

                        for (int j = 0; j < numCells[i]; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (xHolder - s < 0)
                            {
                                xHolder = pbEnd - 1;
                                s = 0;
                            }

                            if (j == numCells[i] - 1)
                            {
                                Volume[xHolder - s, Y[i]] -= totalDeltaArea;
                            }
                            else
                            {
                                Volume[xHolder - s, Y[i]] -= extraDeltaArea;
                                s++;
                            }

                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                }

                if (double.IsInfinity(TElevationDomain[X[i], Y[i]]) || double.IsNegativeInfinity(TElevationDomain[X[i], Y[i]]))
                { }
            }
            if (double.IsInfinity(TElevationDomain[X[i], Y[i]]) || double.IsNegativeInfinity(TElevationDomain[X[i], Y[i]]))
            { }
        }



        void AdjustShore_Part2(int i)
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

            double DeltaArea;       // Holds change in area for cell (m^2)
            


            if (FlowThroughCell[i] == 'L')
            {
                VolumeIn[i] = ActualVolumeAcross[i];
                VolumeOut[i] = ActualVolumeAcross[i - 1];
            }
            if (FlowThroughCell[i] == 'C')
            {
                VolumeIn[i] = ActualVolumeAcross[i];
                VolumeOut[i] = -ActualVolumeAcross[i - 1];
            }
            if (FlowThroughCell[i] == 'D')
            {
                VolumeIn[i] = -ActualVolumeAcross[i - 1];
                VolumeOut[i] = ActualVolumeAcross[i];
            }
            if (FlowThroughCell[i] == 'R')
            {
                VolumeIn[i] = ActualVolumeAcross[i - 1];
                VolumeOut[i] = ActualVolumeAcross[i];
            }

            //if (X[i] == xDisplayStart)
            //{
            
            

            //}

            //if (X[i] == pbEnd / 2)
            //{
            //    StreamWriter SandOut_File_m = File.AppendText("OUTPUT_FILES/SandOut_middle.out");
            //    SandOut_File_m.Write(counter + " " + X[i] + " " + Y[i] + " " + ((VolumeOut[i] / CellWidth) / 2) + Environment.NewLine);
            //    SandOut_File_m.Close();
            //} 

            //if (X[i] == xDisplayEnd)
            //{
            //    StreamWriter SandOut_File_e = File.AppendText("OUTPUT_FILES/SandOut_end.out");
            //    SandOut_File_e.Write(counter + " " + X[i] + " " + Y[i] + " " + ((VolumeOut[i] / CellWidth) / 2) + Environment.NewLine);
            //    SandOut_File_e.Close();
            //}

            //DeltaArea = ((((VolumeIn[i] - VolumeOut[i]) / 100) / 2));
            DeltaArea = (VolumeIn[i] - VolumeOut[i]) / (CellWidth * CellWidth);


            //if (X[i] == 1000 && Y[i] > 250 && hit == 0)
            //{
            //    StreamWriter SandOut_File_s = File.AppendText("OUTPUT_FILES/SandOut_start.out");
            //    //StreamWriter Delta_File = File.AppendText("OUTPUT_FILES/Delta_File.out");

            //    ////if (X[i] == 1)
            //    ////{
            //    ////    SandOut_File_s.Write(Environment.NewLine);
            //    ////    Delta_File.Write(Environment.NewLine);
            //    ////}

            //    //Delta_File.Write(counter + " " + X[i] + " " + Y[i] + " " + DeltaArea + Environment.NewLine);
            //    //Delta_File.Close();

            //    SandOut_File_s.Write(counter + " " + DirectionAcrossBorder[i] + " " + X[i] + " " + Y[i] + " " + (VolumeIn[i] / (CellWidth * CellWidth)) + " " + (VolumeOut[i] / (CellWidth * CellWidth)) + " " + DeltaArea + " " + VolumeAcrossBorder[i] + " " + ActualVolumeAcross[i] + Environment.NewLine);
            //    SandOut_File_s.Close();

            //    hit = 1;

            //}
            
            
            
            if (HaveSinks == 1)
            {
                for (int Sx = 0; Sx < SinkX.Length; Sx++)
                {
                    if (X[i] == SinkX[Sx])
                    {
                        DeltaArea = 0;
                    }
                }
            }
            

            
            int CellCount = 0;
            double firstDeltaArea;
            double A2;                                                                                          // End Amount
            double P2;                                                                                          // Start Amount
            double t2;
            double A3;                                                                                          // End Amount
            double P3;                                                                                          // Start Amount
            double t3;                                                                                          // time
            double decayRate1;

            double averageChange = Math.Abs(DeltaArea / MaxDist);
            int shortShoreface = 10;


            if (DeltaArea != 0)
            {  
                // Delta Area > 0
                //
                if (DeltaArea > 0)
                {


                    if (numCells[i] < shortShoreface)
                    {
                        //double firstDeltaArea = DeltaArea / numCells[i];
                        firstDeltaArea = DeltaArea / MaxDist;
                        A2 = Math.Abs(DeltaArea - firstDeltaArea);                                                       // End Amount
                        P2 = 1;                                                                                          // Start Amount
                        t2 = MaxDist; 
                    }
                    else
                    {
                        firstDeltaArea = DeltaArea / numCells[i];
                        A2 = Math.Abs(DeltaArea - firstDeltaArea);                                                       // End Amount
                        P2 = 1;                                                                                          // Start Amount
                        t2 = numCells[i];                                                                                   // time
                    }

                    if (numCells[i] <= 1)
                    {
                        numCells[i] = 2;
                        t2 = 1;
                    }

                    decayRate1 = (Math.Log(A2 / P2)) / t2;                                                           // r, decay rate              

                    //double firstDeltaArea = DeltaArea * decayRate1;
                    
                    int jj = 0;

                    if (AboveWater[X[i], Y[i]] == 1)
                    {
                        if (direction[i] == 1)
                        {
                            if (VolumeChange[X[i], Y[i] + 1] < averageChange && AboveWater[X[i], Y[i] + 1] == 0)
                            {
                                VolumeChange[X[i], Y[i] + 1] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 2)
                        {
                            if (VolumeChange[X[i] + 1, Y[i] + 1] < averageChange && AboveWater[X[i] + 1, Y[i] + 1] == 0)
                            {
                                VolumeChange[X[i] + 1, Y[i] + 1] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 3)
                        {
                            if (VolumeChange[X[i] + 1, Y[i]] < averageChange && AboveWater[X[i] + 1, Y[i]] == 0)
                            {
                                VolumeChange[X[i] + 1, Y[i]] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 4)
                        {
                            if (VolumeChange[X[i] + 1, Y[i] - 1] < averageChange && AboveWater[X[i] + 1, Y[i] - 1] == 0)
                            {
                                VolumeChange[X[i] + 1, Y[i] - 1] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 5)
                        {
                            if (VolumeChange[X[i], Y[i] - 1] < averageChange && AboveWater[X[i], Y[i] - 1] == 0)
                            {
                                VolumeChange[X[i], Y[i] - 1] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 6)
                        {
                            if (VolumeChange[X[i] - 1, Y[i] - 1] < averageChange && AboveWater[X[i] - 1, Y[i] - 1] == 0)
                            {
                                VolumeChange[X[i] - 1, Y[i] - 1] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 7)
                        {
                            if (VolumeChange[X[i] - 1, Y[i]] < averageChange && AboveWater[X[i] - 1, Y[i]] == 0)
                            {
                                VolumeChange[X[i] - 1, Y[i]] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 8)
                        {
                            if (VolumeChange[X[i] - 1, Y[i] + 1] < averageChange && AboveWater[X[i] - 1, Y[i] + 1] == 0)
                            {
                                VolumeChange[X[i] - 1, Y[i] + 1] += firstDeltaArea;
                            }
                        }
                        numCells[i]--;
                        jj = 2;
                    }
                    else
                    {
                        if (VolumeChange[X[i], Y[i]] < averageChange && AboveWater[X[i], Y[i]] == 0)
                        {
                            VolumeChange[X[i], Y[i]] += firstDeltaArea;
                        }
                        numCells[i]--;
                        jj = 1;
                    }

                    int xHolder;
                    int s = 0;

                    double extraDeltaArea = DeltaArea - firstDeltaArea;         // How much material do we have?
                    double totalDeltaArea = DeltaArea - firstDeltaArea;         // Keep tracks of little bits that are left.
                    double A = DeltaArea - firstDeltaArea;                      // End Amount
                    double P = 1;                                               // Start Amount
                    double t;

                    if (numCells[i] < shortShoreface)
                    {
                        t = MaxDist - jj;                                     // time
                    }
                    else
                    {
                        t = numCells[i] - jj;
                    }

                    double decayRate = (Math.Log(A / P)) / t;     // r, decay rate

                    if (direction[i] == 1)  // Up
                    {
                        for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            //if (j == numCells[i] - 1 && AboveWater[X[i], Y[i] + j] == 0)
                            //{
                            //    VolumeChange[X[i], Y[i] + j] += totalDeltaArea;
                            //}
                            if (Y[i] + j >= ymax)
                            {
                                lost += totalDeltaArea;
                                totalDeltaArea = 0;
                            }
                            else if (AboveWater[X[i], Y[i] + j] == 0 && VolumeChange[X[i], Y[i] + j] < averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[X[i], Y[i] + j] += totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[X[i], Y[i] + j] += extraDeltaArea;
                                }
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 3)  // Right
                    {
                        xHolder = X[i];

                        for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (xHolder + s > pbEnd - 1)
                            {
                                xHolder = 0;
                                s = 0;
                            }
                            else if (AboveWater[xHolder + s, Y[i]] == 0 && VolumeChange[xHolder + s, Y[i]] < averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[xHolder + s, Y[i]] += totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[xHolder + s, Y[i]] += extraDeltaArea;
                                }
                                s++;
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }

                        // Turn direction to up
                        // Share rest with north going cells, along all X-numcells
                        if (totalDeltaArea > 0)
                        {
                            int k = 1;
                            
                            
                            //int n = 0;

                            //    while (totalDeltaArea > 0)
                            //    {


                            //        for (int m = 0; m < numCells[i] && totalDeltaArea > 0; m++)
                            //        {
                            //            extraDeltaArea = totalDeltaArea * decayRate;

                            //            if (Y[i] + k >= ymax)
                            //            {
                            //                lost += totalDeltaArea;
                            //                totalDeltaArea = 0;
                            //                break;
                            //            }
                            //            else if (xHolder + n > pbEnd - 1)
                            //            {
                            //                xHolder = 0;
                            //                n = 0;
                            //            }
                            //            if (AboveWater[xHolder + n, Y[i] + k] == 0 && VolumeChange[xHolder + n, Y[i] + k] < averageChange)
                            //            {
                            //                if (totalDeltaArea < extraDeltaArea)
                            //                {
                            //                    VolumeChange[xHolder + n, Y[i] + k] += totalDeltaArea;
                            //                }
                            //                else
                            //                {
                            //                    VolumeChange[xHolder + n, Y[i] + k] += extraDeltaArea;
                            //                }
                            //            }

                            //            totalDeltaArea -= extraDeltaArea;
                            //            n++;
                            //        }
                            //        n = 0;
                            //        xHolder = X[i];
                            //        k++;
                            //    }

                            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
                            {
                                extraDeltaArea = totalDeltaArea * decayRate;

                                //if (Y[i] + k < ymax && AboveWater[X[i], Y[i] + k] == 0)
                                //{
                                //if (j == MaxDist - 1)
                                //{
                                //    VolumeChange[X[i], Y[i] + k] += totalDeltaArea;
                                //}
                                if (Y[i] + k >= ymax)
                                {
                                    lost += totalDeltaArea;
                                    totalDeltaArea = 0;
                                }
                                else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] < averageChange)
                                {
                                    if (totalDeltaArea < extraDeltaArea)
                                    {
                                        VolumeChange[X[i], Y[i] + k] += totalDeltaArea;
                                        totalDeltaArea = 0;
                                        extraDeltaArea = 0;
                                    }
                                    else
                                    {
                                        VolumeChange[X[i], Y[i] + k] += extraDeltaArea;
                                    }
                                }
                                k++;
                                totalDeltaArea -= extraDeltaArea;
                                //}
                                //else
                                //{
                                //    totalDeltaArea = 0;
                                //    break;
                                //}
                            }
                        }
                    }
                    else if (direction[i] == 5)  // Bottom
                    {
                        for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            //if (j == numCells[i] - 1 && AboveWater[X[i], Y[i] - j] == 0)
                            //{
                            //    VolumeChange[X[i], Y[i] - j] += totalDeltaArea;
                            //}
                            if (Y[i] - j >= ymax)
                            {
                                lost += totalDeltaArea;
                                totalDeltaArea = 0;
                            }
                            else if (AboveWater[X[i], Y[i] - j] == 0 && VolumeChange[X[i], Y[i] - j] < averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[X[i], Y[i] - j] += totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[X[i], Y[i] - j] += extraDeltaArea;
                                }
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 7)  // Left
                    {
                        xHolder = X[i];

                        for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (xHolder - s < 0)
                            {
                                xHolder = pbEnd - 1;
                                s = 0;
                            }
                            //if (j == numCells[i] - 1)
                            //{
                            //    VolumeChange[xHolder - s, Y[i]] += totalDeltaArea;
                            //}
                            else if (AboveWater[xHolder - s, Y[i]] == 0 && VolumeChange[xHolder - s, Y[i]] < averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[xHolder - s, Y[i]] += totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[xHolder - s, Y[i]] += extraDeltaArea;
                                }
                                s++;
                            }

                            totalDeltaArea -= extraDeltaArea;
                        }

                        //// Turn direction to up
                        //// Share rest with north going cells, along all X-numcells
                        //if (totalDeltaArea > 0)
                        //{
                        //    int k = 1;
                        //    int n = 0;

                        //    while (totalDeltaArea > 0)
                        //    {
                                

                        //        for (int m = 0; m < numCells[i] && totalDeltaArea > 0; m++)
                        //        {
                        //            extraDeltaArea = totalDeltaArea * decayRate;
                                    
                        //            if (Y[i] + k >= ymax)
                        //            {
                        //                lost += totalDeltaArea;
                        //                totalDeltaArea = 0;
                        //                break;
                        //            }
                        //            else if (xHolder - n < 0)
                        //            {
                        //                xHolder = pbEnd - 1;
                        //                n = 0;
                        //            }
                        //            if (AboveWater[xHolder - n, Y[i] + k] == 0 && VolumeChange[xHolder - n, Y[i] + k] < averageChange)
                        //            {
                        //                if (totalDeltaArea < extraDeltaArea)
                        //                {
                        //                    VolumeChange[xHolder - n, Y[i] + k] += totalDeltaArea;
                        //                }
                        //                else
                        //                {
                        //                    VolumeChange[xHolder - n, Y[i] + k] += extraDeltaArea;
                        //                }
                        //            }

                        //            totalDeltaArea -= extraDeltaArea;
                        //            n++;
                        //        }
                        //        n = 0;
                        //        xHolder = X[i];
                        //        k++;
                        //    }


                        if (totalDeltaArea > 0)
                        {
                            // Turn direction to up

                            int k = 1;

                            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
                            {
                                extraDeltaArea = totalDeltaArea * decayRate;

                                //if (Y[i] + k < ymax && AboveWater[X[i], Y[i] + k] == 0)
                                //{
                                //if (j == MaxDist - 1)
                                //{
                                //    VolumeChange[X[i], Y[i] + k] += totalDeltaArea;
                                //}
                                if (Y[i] + k >= ymax)
                                {
                                    lost += totalDeltaArea;
                                    totalDeltaArea = 0;
                                }
                                else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] < averageChange)
                                {
                                    if (totalDeltaArea < extraDeltaArea)
                                    {
                                        VolumeChange[X[i], Y[i] + k] = +totalDeltaArea;
                                        totalDeltaArea = 0;
                                        extraDeltaArea = 0;
                                    }
                                    else
                                    {
                                        VolumeChange[X[i], Y[i] + k] += extraDeltaArea;
                                    }
                                }
                                k++;
                                totalDeltaArea -= extraDeltaArea;
                                //}
                                //else
                                //{
                                //    totalDeltaArea = 0;
                                //    break;
                                //}
                            }
                        }
                    }
                }

                //
                // Delta Area < 0
                //
                else if (DeltaArea < 0)
                {
                    averageChange = averageChange * -1;

                    if (numCells[i] < shortShoreface)
                    {
                        //double firstDeltaArea = DeltaArea / numCells[i];
                        firstDeltaArea = DeltaArea / MaxDist;
                        A3 = Math.Abs(DeltaArea - firstDeltaArea);                                                       // End Amount
                        P3 = 1;                                                                                          // Start Amount
                        t3 = MaxDist;
                    }
                    else
                    {
                        firstDeltaArea = DeltaArea / numCells[i];
                        A3 = Math.Abs(DeltaArea - firstDeltaArea);                                                       // End Amount
                        P3 = 1;                                                                                          // Start Amount
                        t3 = numCells[i];                                                                                    // time
                    }
                    
                    if (numCells[i] <= 1)
                    {
                        numCells[i] = 2;
                        t3 = 1;
                    }
                    
                    decayRate1 = (Math.Log(A3 / P3)) / t3;                                                           // r, decay rate              


                    //double firstDeltaArea = DeltaArea * decayRate1;                  // /2 works with DeltaArea/100


                    if (VolumeChange[X[i], Y[i]] > averageChange)
                    {
                        VolumeChange[X[i], Y[i]] += firstDeltaArea;
                    }
                    numCells[i]--;

                    int xHolder;
                    int s = 0;

                    double extraDeltaArea = Math.Abs(DeltaArea - firstDeltaArea);           // How much material do we have?
                    double totalDeltaArea = Math.Abs(DeltaArea - firstDeltaArea);           // Keep tracks of little bits that are left.
                    double A = Math.Abs(DeltaArea - firstDeltaArea);                        // End Amount
                    double P = 1;                                                           // Start Amount
                    double t;

                    if (numCells[i] < shortShoreface)
                    {
                        t = MaxDist - 1;                                     // time
                    }
                    else
                    {
                        t = numCells[i] - 1;
                    }                                             // time

                    

                    double decayRate = Math.Log(A / P) / t;     // r, decay rate

                    if (direction[i] == 1)  // Up
                    {
                        for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            //if (j == numCells[i] - 1 && AboveWater[X[i], Y[i] + j] == 0)
                            //{
                            //    VolumeChange[X[i], Y[i] + j] -= extraDeltaArea;
                            //}
                            if (Y[i] + j >= ymax)
                            {
                                lost += totalDeltaArea;
                                totalDeltaArea = 0;
                            }
                            else if (AboveWater[X[i], Y[i] + j] == 0 && VolumeChange[X[i], Y[i] + j] > averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[X[i], Y[i] + j] -= totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[X[i], Y[i] + j] -= extraDeltaArea;
                                }
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 3)  // Right
                    {
                        xHolder = X[i];

                        for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (xHolder + s > pbEnd - 1)
                            {
                                xHolder = 0;
                                s = 0;
                            }
                            //if (j == numCells[i] - 1)
                            //{
                            //    VolumeChange[xHolder + s, Y[i]] -= totalDeltaArea;
                            //    s++;
                            //}
                            else if (AboveWater[xHolder + s, Y[i]] == 0 && VolumeChange[xHolder + s, Y[i]] > averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[xHolder + s, Y[i]] -= totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[xHolder + s, Y[i]] -= extraDeltaArea;
                                }
                                s++;
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }

                        //if (totalDeltaArea > 0)
                        //{
                        //    int k = 1;
                        //    int n = 0;

                        //    while (totalDeltaArea > 0)
                        //    {
                                

                        //        for (int m = 0; m < numCells[i] && totalDeltaArea > 0; m++)
                        //        {
                        //            extraDeltaArea = totalDeltaArea * decayRate;

                        //            if (Y[i] + k >= ymax)
                        //            {
                        //                lost += totalDeltaArea;
                        //                totalDeltaArea = 0;
                        //                break;
                        //            }
                        //            else if (xHolder + n > pbEnd - 1)
                        //            {
                        //                xHolder = 0;
                        //                n = 0;
                        //            }
                        //            if (AboveWater[xHolder + n, Y[i] + k] == 0 && VolumeChange[xHolder + n, Y[i] + k] < averageChange)
                        //            {
                        //                if (totalDeltaArea < extraDeltaArea)
                        //                {
                        //                    VolumeChange[xHolder + n, Y[i] + k] -= totalDeltaArea;
                        //                }
                        //                else
                        //                {
                        //                    VolumeChange[xHolder + n, Y[i] + k] -= extraDeltaArea;
                        //                }
                        //            }

                        //            totalDeltaArea -= extraDeltaArea;
                        //            n++;
                        //        }
                        //        n = 0;
                        //        xHolder = X[i];
                        //        k++;
                        //    }
                        //}

                        if (totalDeltaArea > 0)
                        {
                            // Turn direction to up

                            int k = 1;

                            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
                            {
                                extraDeltaArea = totalDeltaArea * decayRate;

                                //if (Y[i] + k < ymax && AboveWater[X[i], Y[i] + k] == 0)
                                //{
                                //if (j == MaxDist - 1)
                                //{
                                //    VolumeChange[X[i], Y[i] + k] += totalDeltaArea;
                                //}
                                if (Y[i] + k >= ymax)
                                {
                                    lost += totalDeltaArea;
                                    totalDeltaArea = 0;
                                }
                                else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] > averageChange)
                                {
                                    if (totalDeltaArea < extraDeltaArea)
                                    {
                                        VolumeChange[X[i], Y[i] + k] -= totalDeltaArea;
                                        totalDeltaArea = 0;
                                        extraDeltaArea = 0;
                                    }
                                    else
                                    {
                                        VolumeChange[X[i], Y[i] + k] -= extraDeltaArea;
                                    }
                                }
                                k++;
                                totalDeltaArea -= extraDeltaArea;
                                //}
                                //else
                                //{
                                //    totalDeltaArea = 0;
                                //    break;
                                //}
                            }
                        }
                    }
                    else if (direction[i] == 5)  // Bottom
                    {
                        for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            //if (j == numCells[i] - 1 && AboveWater[X[i], Y[i] - j] == 0)
                            //{
                            //    VolumeChange[X[i], Y[i] - j] -= totalDeltaArea;
                            //}
                            if (Y[i] - j >= ymax)
                            {
                                lost += totalDeltaArea;
                                totalDeltaArea = 0;
                            }
                            else if (AboveWater[X[i], Y[i] - j] == 0 && VolumeChange[X[i], Y[i] - j] > averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[X[i], Y[i] - j] -= totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[X[i], Y[i] - j] -= extraDeltaArea;
                                }
                            }
                            totalDeltaArea -= extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 7)  // Left
                    {
                        xHolder = X[i];

                        for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = totalDeltaArea * decayRate;

                            if (xHolder - s < 0)
                            {
                                xHolder = pbEnd - 1;
                                s = 0;
                            }

                            //if (j == numCells[i] - 1)
                            //{
                            //    VolumeChange[xHolder - s, Y[i]] -= totalDeltaArea;
                            //}
                            else if (AboveWater[xHolder - s, Y[i]] == 0 && VolumeChange[xHolder - s, Y[i]] > averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[xHolder - s, Y[i]] -= totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[xHolder - s, Y[i]] -= extraDeltaArea;
                                }
                                s++;
                            }

                            totalDeltaArea -= extraDeltaArea;
                        }

                        //// Turn direction to up
                        //// Share rest with north going cells, along all X-numcells
                        //if (totalDeltaArea > 0)
                        //{
                        //    int k = 1;
                        //    int n = 0;

                        //    while (totalDeltaArea > 0)
                        //    {
                                

                        //        for (int m = 0; m < numCells[i] && totalDeltaArea > 0; m++)
                        //        {
                        //            extraDeltaArea = totalDeltaArea * decayRate;
                                    
                        //            if (Y[i] + k >= ymax)
                        //            {
                        //                lost += totalDeltaArea;
                        //                totalDeltaArea = 0;
                        //                break;
                        //            }
                        //            else if (xHolder - n < 0)
                        //            {
                        //                xHolder = pbEnd - 1;
                        //                n = 0;
                        //            }
                        //            if (AboveWater[xHolder - n, Y[i] + k] == 0 && VolumeChange[xHolder - n, Y[i] + k] < averageChange)
                        //            {
                        //                if (totalDeltaArea < extraDeltaArea)
                        //                {
                        //                    VolumeChange[xHolder - n, Y[i] + k] -= totalDeltaArea;
                        //                }
                        //                else
                        //                {
                        //                    VolumeChange[xHolder - n, Y[i] + k] -= extraDeltaArea;
                        //                }
                        //            }

                        //            totalDeltaArea -= extraDeltaArea;
                        //            n++;
                        //        }
                        //        n = 0;
                        //        xHolder = X[i];
                        //        k++;
                        //    }
                        //}

                        if (totalDeltaArea > 0)
                        {
                            // Turn direction to up

                            int k = 1;

                            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
                            {
                                extraDeltaArea = totalDeltaArea * decayRate;

                                //if (Y[i] + k < ymax && AboveWater[X[i], Y[i] + k] == 0)
                                //{
                                //if (j == MaxDist - 1)
                                //{
                                //    VolumeChange[X[i], Y[i] + k] += totalDeltaArea;
                                //}
                                if (Y[i] + k >= ymax)
                                {
                                    lost += totalDeltaArea;
                                    totalDeltaArea = 0;
                                }
                                else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] > averageChange)
                                {
                                    if (totalDeltaArea < extraDeltaArea)
                                    {
                                        VolumeChange[X[i], Y[i] + k] -= totalDeltaArea;
                                        totalDeltaArea = 0;
                                        extraDeltaArea = 0;
                                    }
                                    else
                                    {
                                        VolumeChange[X[i], Y[i] + k] -= extraDeltaArea;
                                    }
                                }
                                k++;
                                totalDeltaArea -= extraDeltaArea;
                                //}
                                //else
                                //{
                                //    totalDeltaArea = 0;
                                //    break;
                                //}
                            }
                        }
                    }
                }
            }
            //BlockTooBig:
            //    DeltaArea = 0;
        }


        void AdjustShore_reducePertcent1(int i)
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

            double DeltaArea;       // Holds change in area for cell (m^2)



            if (FlowThroughCell[i] == 'L')
            {
                VolumeIn[i] = ActualVolumeAcross[i];
                VolumeOut[i] = ActualVolumeAcross[i - 1];
            }
            if (FlowThroughCell[i] == 'C')
            {
                VolumeIn[i] = ActualVolumeAcross[i];
                VolumeOut[i] = -ActualVolumeAcross[i - 1];
            }
            if (FlowThroughCell[i] == 'D')
            {
                VolumeIn[i] = -ActualVolumeAcross[i - 1];
                VolumeOut[i] = ActualVolumeAcross[i];
            }
            if (FlowThroughCell[i] == 'R')
            {
                VolumeIn[i] = ActualVolumeAcross[i - 1];
                VolumeOut[i] = ActualVolumeAcross[i];
            }

            
            DeltaArea = ((VolumeIn[i] - VolumeOut[i]) / (CellWidth * CellWidth)) / 100;


            if (X[i] == 1000 && Y[i] > 250 && hit == 0)
            {
                StreamWriter SandOut_File_s = File.AppendText("OUTPUT_FILES/SandOut_start.out");
                SandOut_File_s.Write(counter + " " + DirectionAcrossBorder[i] + " " + X[i] + " " + Y[i] + " " + (VolumeIn[i] / (CellWidth * CellWidth)) + " " + (VolumeOut[i] / (CellWidth * CellWidth)) + " " + DeltaArea + " " + VolumeAcrossBorder[i] + " " + ActualVolumeAcross[i] + Environment.NewLine);
                SandOut_File_s.Close();

                hit = 1;
            }


            if (HaveSinks == 1)
            {
                for (int Sx = 0; Sx < SinkX.Length; Sx++)
                {
                    if (X[i] == SinkX[Sx])
                    {
                        DeltaArea = 0;
                    }
                }
            }


            int CellCount = 0;
            double firstDeltaArea;
            double A2;                                                                                          // End Amount
            double P2;                                                                                          // Start Amount
            double t2;
            double A3;                                                                                          // End Amount
            double P3;                                                                                          // Start Amount
            double t3;                                                                                          // time
            double decayRate1;

            double averageChange = 10;
            int shortShoreface = 100;


            if (DeltaArea != 0)
            {
                //
                // Delta Area > 0
                //
                if (DeltaArea > 0)
                {
                    firstDeltaArea = DeltaArea / 80;                // Give 20% to the first cell
                        
                    if (numCells[i] <= 1)
                    {
                        numCells[i] = 2;
                    }
                   
                    int jj = 0;

                    if (AboveWater[X[i], Y[i]] == 1)
                    {
                        if (direction[i] == 1)
                        {
                            if (VolumeChange[X[i], Y[i] + 1] < averageChange && AboveWater[X[i], Y[i] + 1] == 0)
                            {
                                VolumeChange[X[i], Y[i] + 1] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 2)
                        {
                            if (VolumeChange[X[i] + 1, Y[i] + 1] < averageChange && AboveWater[X[i] + 1, Y[i] + 1] == 0)
                            {
                                VolumeChange[X[i] + 1, Y[i] + 1] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 3)
                        {
                            if (VolumeChange[X[i] + 1, Y[i]] < averageChange && AboveWater[X[i] + 1, Y[i]] == 0)
                            {
                                VolumeChange[X[i] + 1, Y[i]] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 4)
                        {
                            if (VolumeChange[X[i] + 1, Y[i] - 1] < averageChange && AboveWater[X[i] + 1, Y[i] - 1] == 0)
                            {
                                VolumeChange[X[i] + 1, Y[i] - 1] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 5)
                        {
                            if (VolumeChange[X[i], Y[i] - 1] < averageChange && AboveWater[X[i], Y[i] - 1] == 0)
                            {
                                VolumeChange[X[i], Y[i] - 1] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 6)
                        {
                            if (VolumeChange[X[i] - 1, Y[i] - 1] < averageChange && AboveWater[X[i] - 1, Y[i] - 1] == 0)
                            {
                                VolumeChange[X[i] - 1, Y[i] - 1] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 7)
                        {
                            if (VolumeChange[X[i] - 1, Y[i]] < averageChange && AboveWater[X[i] - 1, Y[i]] == 0)
                            {
                                VolumeChange[X[i] - 1, Y[i]] += firstDeltaArea;
                            }
                        }
                        else if (direction[i] == 8)
                        {
                            if (VolumeChange[X[i] - 1, Y[i] + 1] < averageChange && AboveWater[X[i] - 1, Y[i] + 1] == 0)
                            {
                                VolumeChange[X[i] - 1, Y[i] + 1] += firstDeltaArea;
                            }
                        }
                        numCells[i]--;
                        jj = 2;
                    }
                    else
                    {
                        if (VolumeChange[X[i], Y[i]] < averageChange && AboveWater[X[i], Y[i]] == 0)
                        {
                            VolumeChange[X[i], Y[i]] += firstDeltaArea;
                        }
                        numCells[i]--;
                        jj = 1;
                    }

                    int xHolder;
                    int s = 0;

                    double extraDeltaArea = DeltaArea - firstDeltaArea;         // How much material do we have?
                    double totalDeltaArea = DeltaArea - firstDeltaArea;         // Keep tracks of little bits that are left.
                    double A = DeltaArea - firstDeltaArea;                      // End Amount
                    double P = 1;                                               // Start Amount
                    double t;

                    if (numCells[i] < shortShoreface)
                    {
                        t = MaxDist - jj;                                     // time
                    }
                    else
                    {
                        t = numCells[i] - jj;
                    }

                    double decayRate = firstDeltaArea / 20;     // r, decay rate
                    double previousDA = firstDeltaArea;


                    if (direction[i] == 1)  // Up
                    {
                        for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = previousDA - decayRate;
                            
                            if (Y[i] + j >= ymax)
                            {
                                lost += totalDeltaArea;
                                totalDeltaArea = 0;
                            }
                            else if (AboveWater[X[i], Y[i] + j] == 0 && VolumeChange[X[i], Y[i] + j] < averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[X[i], Y[i] + j] += totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[X[i], Y[i] + j] += extraDeltaArea;
                                }
                            }
                            totalDeltaArea -= extraDeltaArea;
                            previousDA = extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 3)  // Right
                    {
                        xHolder = X[i];

                        for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = previousDA - decayRate;

                            if (xHolder + s > pbEnd - 1)
                            {
                                xHolder = 0;
                                s = 0;
                            }
                            else if (AboveWater[xHolder + s, Y[i]] == 0 && VolumeChange[xHolder + s, Y[i]] < averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[xHolder + s, Y[i]] += totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[xHolder + s, Y[i]] += extraDeltaArea;
                                }
                                s++;
                            }
                            totalDeltaArea -= extraDeltaArea;
                            previousDA = extraDeltaArea;
                        }

                        // Turn direction to up
                        // Share rest with north going cells, along all X-numcells
                        if (totalDeltaArea > 0)
                        {
                            int k = 1;

                            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
                            {
                                extraDeltaArea = previousDA - decayRate;

                                if (Y[i] + k >= ymax)
                                {
                                    lost += totalDeltaArea;
                                    totalDeltaArea = 0;
                                }
                                else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] < averageChange)
                                {
                                    if (totalDeltaArea < extraDeltaArea)
                                    {
                                        VolumeChange[X[i], Y[i] + k] += totalDeltaArea;
                                        totalDeltaArea = 0;
                                        extraDeltaArea = 0;
                                    }
                                    else
                                    {
                                        VolumeChange[X[i], Y[i] + k] += extraDeltaArea;
                                    }
                                }
                                k++;

                                totalDeltaArea -= extraDeltaArea;
                                previousDA = extraDeltaArea;
                            }
                        }
                    }
                    else if (direction[i] == 5)  // Bottom
                    {
                        for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = previousDA - decayRate;

                            if (Y[i] - j >= ymax)
                            {
                                lost += totalDeltaArea;
                                totalDeltaArea = 0;
                            }
                            else if (AboveWater[X[i], Y[i] - j] == 0 && VolumeChange[X[i], Y[i] - j] < averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[X[i], Y[i] - j] += totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[X[i], Y[i] - j] += extraDeltaArea;
                                }
                            }
                            totalDeltaArea -= extraDeltaArea;
                            previousDA = extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 7)  // Left
                    {
                        xHolder = X[i];

                        for (int j = jj; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = previousDA - decayRate;

                            if (xHolder - s < 0)
                            {
                                xHolder = pbEnd - 1;
                                s = 0;
                            }
                            else if (AboveWater[xHolder - s, Y[i]] == 0 && VolumeChange[xHolder - s, Y[i]] < averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[xHolder - s, Y[i]] += totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[xHolder - s, Y[i]] += extraDeltaArea;
                                }
                                s++;
                            }

                            totalDeltaArea -= extraDeltaArea;
                            previousDA = extraDeltaArea;
                        }


                        if (totalDeltaArea > 0)
                        {
                            // Turn direction to up

                            int k = 1;

                            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
                            {
                                extraDeltaArea = previousDA - decayRate;

                                if (Y[i] + k >= ymax)
                                {
                                    lost += totalDeltaArea;
                                    totalDeltaArea = 0;
                                }
                                else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] < averageChange)
                                {
                                    if (totalDeltaArea < extraDeltaArea)
                                    {
                                        VolumeChange[X[i], Y[i] + k] += totalDeltaArea;
                                        totalDeltaArea = 0;
                                        extraDeltaArea = 0;
                                    }
                                    else
                                    {
                                        VolumeChange[X[i], Y[i] + k] += extraDeltaArea;
                                    }
                                }
                                k++;
                                totalDeltaArea -= extraDeltaArea;
                                previousDA = extraDeltaArea;
                            }
                        }
                    }
                }

                //
                // Delta Area < 0
                //
                else if (DeltaArea < 0)
                {
                    averageChange = averageChange * -1;

                    firstDeltaArea = DeltaArea / 80;                                    // Give 20% to the first cell

                    if (numCells[i] <= 1)
                    {
                        numCells[i] = 2;
                    }            
                             
                    if (VolumeChange[X[i], Y[i]] > averageChange)
                    {
                        VolumeChange[X[i], Y[i]] += firstDeltaArea;
                    }
                    numCells[i]--;

                    int xHolder;
                    int s = 0;

                    double extraDeltaArea = Math.Abs(DeltaArea + firstDeltaArea);           // How much material do we have?
                    double totalDeltaArea = Math.Abs(DeltaArea + firstDeltaArea);           // Keep tracks of little bits that are left.
                    double A = Math.Abs(DeltaArea + firstDeltaArea);                        // End Amount
                    double P = 1;                                                           // Start Amount
                    double t;

                    if (numCells[i] < shortShoreface)
                    {
                        t = MaxDist - 1;                                     // time
                    }
                    else
                    {
                        t = numCells[i] - 1;
                    }                                             // time



                    double decayRate = Math.Abs(firstDeltaArea / 20);     // r, decay rate
                    double previousDA = Math.Abs(firstDeltaArea);

                    if (direction[i] == 1)  // Up
                    {
                        for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = previousDA - decayRate;

                            if (Y[i] + j >= ymax)
                            {
                                lost += totalDeltaArea;
                                totalDeltaArea = 0;
                            }
                            else if (AboveWater[X[i], Y[i] + j] == 0 && VolumeChange[X[i], Y[i] + j] > averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[X[i], Y[i] + j] -= totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[X[i], Y[i] + j] -= extraDeltaArea;
                                }
                            }
                            totalDeltaArea -= extraDeltaArea;
                            previousDA = extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 3)  // Right
                    {
                        xHolder = X[i];

                        for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = previousDA - decayRate;

                            if (xHolder + s > pbEnd - 1)
                            {
                                xHolder = 0;
                                s = 0;
                            }
                            else if (AboveWater[xHolder + s, Y[i]] == 0 && VolumeChange[xHolder + s, Y[i]] > averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[xHolder + s, Y[i]] -= totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[xHolder + s, Y[i]] -= extraDeltaArea;
                                }
                                s++;
                            }
                            totalDeltaArea -= extraDeltaArea;
                            previousDA = extraDeltaArea;
                        }

                       
                        if (totalDeltaArea > 0)
                        {
                            // Turn direction to up

                            int k = 1;

                            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
                            {
                                extraDeltaArea = previousDA - decayRate;


                                if (Y[i] + k >= ymax)
                                {
                                    lost += totalDeltaArea;
                                    totalDeltaArea = 0;
                                }
                                else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] > averageChange)
                                {
                                    if (totalDeltaArea < extraDeltaArea)
                                    {
                                        VolumeChange[X[i], Y[i] + k] -= totalDeltaArea;
                                        totalDeltaArea = 0;
                                        extraDeltaArea = 0;
                                    }
                                    else
                                    {
                                        VolumeChange[X[i], Y[i] + k] -= extraDeltaArea;
                                    }
                                }
                                k++;
                                totalDeltaArea -= extraDeltaArea;
                                previousDA = extraDeltaArea;
                            }
                        }
                    }
                    else if (direction[i] == 5)  // Bottom
                    {
                        for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = previousDA - decayRate;

                            if (Y[i] - j >= ymax)
                            {
                                lost += totalDeltaArea;
                                totalDeltaArea = 0;
                            }
                            else if (AboveWater[X[i], Y[i] - j] == 0 && VolumeChange[X[i], Y[i] - j] > averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[X[i], Y[i] - j] -= totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[X[i], Y[i] - j] -= extraDeltaArea;
                                }
                            }
                            totalDeltaArea -= extraDeltaArea;
                            previousDA = extraDeltaArea;
                        }
                    }
                    else if (direction[i] == 7)  // Left
                    {
                        xHolder = X[i];

                        for (int j = 0; j < numCells[i] && totalDeltaArea > 0; j++)
                        {
                            extraDeltaArea = previousDA - decayRate;

                            if (xHolder - s < 0)
                            {
                                xHolder = pbEnd - 1;
                                s = 0;
                            }

                            else if (AboveWater[xHolder - s, Y[i]] == 0 && VolumeChange[xHolder - s, Y[i]] > averageChange)
                            {
                                if (totalDeltaArea < extraDeltaArea)
                                {
                                    VolumeChange[xHolder - s, Y[i]] -= totalDeltaArea;
                                    totalDeltaArea = 0;
                                    extraDeltaArea = 0;
                                }
                                else
                                {
                                    VolumeChange[xHolder - s, Y[i]] -= extraDeltaArea;
                                }
                                s++;
                            }

                            totalDeltaArea -= extraDeltaArea;
                            previousDA = extraDeltaArea;
                        }

                        
                        if (totalDeltaArea > 0)
                        {
                            // Turn direction to up

                            int k = 1;

                            for (int j = numCells[i]; j < MaxDist && totalDeltaArea > 0; j++)
                            {
                                extraDeltaArea = previousDA - decayRate;

                                if (Y[i] + k >= ymax)
                                {
                                    lost += totalDeltaArea;
                                    totalDeltaArea = 0;
                                }
                                else if (AboveWater[X[i], Y[i] + k] == 0 && VolumeChange[X[i], Y[i] + k] > averageChange)
                                {
                                    if (totalDeltaArea < extraDeltaArea)
                                    {
                                        VolumeChange[X[i], Y[i] + k] -= totalDeltaArea;
                                        totalDeltaArea = 0;
                                        extraDeltaArea = 0;
                                    }
                                    else
                                    {
                                        VolumeChange[X[i], Y[i] + k] -= extraDeltaArea;
                                    }
                                }
                                k++;
                                totalDeltaArea -= extraDeltaArea;
                                previousDA = extraDeltaArea;

                            }
                        }
                    }
                }
            }
        }


    }
}

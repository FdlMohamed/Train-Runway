<?xml version="1.0" encoding="UTF-8"?>
<!--
    trains.xsl
    XSLT Stylesheet to transform transport.xml into a structured HTML page.
    DSS University Project – Part 1
    Student: [Your Name]   Group: [Your Group]
-->
<xsl:stylesheet version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform">

    <!-- Output as HTML with UTF-8 encoding -->
    <xsl:output method="html" encoding="UTF-8" indent="yes"/>

    <!-- ============================================================
         ROOT TEMPLATE – builds the full HTML skeleton
         ============================================================ -->
    <xsl:template match="/">
        <html lang="en">
        <head>
            <meta charset="UTF-8"/>
            <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
            <title>Algerian Railway – Trip Catalog</title>
            <style>
                /* ---- General reset and body ---- */
                * { box-sizing: border-box; margin: 0; padding: 0; }
                body {
                    font-family: 'Segoe UI', Arial, sans-serif;
                    background: #f0f4f8;
                    color: #2d3748;
                }

                /* ---- Header banner ---- */
                header {
                    background: linear-gradient(135deg, #1a365d, #2b6cb0);
                    color: white;
                    padding: 28px 40px;
                    border-bottom: 4px solid #e53e3e;
                }
                header h1 { font-size: 2em; letter-spacing: 1px; }
                header .subtitle {
                    margin-top: 6px;
                    font-size: 1em;
                    opacity: 0.85;
                }
                .student-info {
                    margin-top: 12px;
                    background: rgba(255,255,255,0.15);
                    display: inline-block;
                    padding: 6px 14px;
                    border-radius: 4px;
                    font-size: 0.92em;
                }

                /* ---- Main content area ---- */
                main { max-width: 1100px; margin: 30px auto; padding: 0 20px; }

                /* ---- Stats bar ---- */
                .stats-bar {
                    display: flex;
                    gap: 16px;
                    margin-bottom: 28px;
                    flex-wrap: wrap;
                }
                .stat-card {
                    background: white;
                    border-left: 4px solid #2b6cb0;
                    padding: 12px 20px;
                    border-radius: 6px;
                    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
                    flex: 1;
                    min-width: 140px;
                }
                .stat-card .num { font-size: 1.6em; font-weight: 700; color: #2b6cb0; }
                .stat-card .lbl { font-size: 0.8em; color: #718096; margin-top: 2px; }

                /* ---- Line section ---- */
                .line-section {
                    background: white;
                    border-radius: 8px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.09);
                    margin-bottom: 30px;
                    overflow: hidden;
                }
                .line-header {
                    background: #2b6cb0;
                    color: white;
                    padding: 14px 22px;
                    display: flex;
                    align-items: center;
                    gap: 12px;
                }
                .line-badge {
                    background: #e53e3e;
                    color: white;
                    font-weight: 700;
                    font-size: 0.95em;
                    padding: 4px 10px;
                    border-radius: 4px;
                }
                .line-route { font-size: 1.12em; font-weight: 600; }
                .line-arrow { margin: 0 6px; opacity: 0.8; }

                /* ---- Trip table ---- */
                table {
                    width: 100%;
                    border-collapse: collapse;
                    font-size: 0.92em;
                }
                thead tr { background: #ebf4ff; }
                thead th {
                    padding: 11px 14px;
                    text-align: left;
                    font-weight: 600;
                    color: #2c5282;
                    border-bottom: 2px solid #bee3f8;
                    white-space: nowrap;
                }
                tbody tr { border-bottom: 1px solid #e2e8f0; }
                tbody tr:last-child { border-bottom: none; }
                tbody tr:hover { background: #f7faff; }
                td {
                    padding: 11px 14px;
                    vertical-align: top;
                }

                /* ---- Type badges ---- */
                .badge {
                    display: inline-block;
                    padding: 2px 9px;
                    border-radius: 12px;
                    font-size: 0.82em;
                    font-weight: 600;
                    white-space: nowrap;
                }
                .badge-Normal  { background: #bee3f8; color: #2c5282; }
                .badge-Rapid   { background: #fef3c7; color: #92400e; }
                .badge-Coradia { background: #c6f6d5; color: #22543d; }
                .badge-Express { background: #fed7e2; color: #97266d; }

                /* ---- Class / price list inside a cell ---- */
                .class-list { list-style: none; }
                .class-list li {
                    padding: 2px 0;
                    display: flex;
                    gap: 6px;
                    align-items: center;
                }
                .class-tag {
                    font-size: 0.78em;
                    background: #e2e8f0;
                    color: #4a5568;
                    border-radius: 3px;
                    padding: 1px 6px;
                    font-weight: 600;
                }
                .class-tag.vip { background: #faf089; color: #744210; }
                .price { font-weight: 600; color: #276749; }

                /* ---- Days ---- */
                .days { font-size: 0.82em; color: #718096; font-style: italic; }

                /* ---- Footer ---- */
                footer {
                    text-align: center;
                    padding: 24px;
                    color: #a0aec0;
                    font-size: 0.85em;
                    margin-top: 10px;
                }
            </style>
        </head>
        <body>

            <!-- === HEADER === -->
            <header>
                <h1>🚆 Algerian National Railways – Trip Catalog</h1>
                <p class="subtitle">XML to HTML transformation via XSLT</p>
                <div class="student-info">
                    Student: <strong>[Your Name]</strong>
                    &#160;|&#160;
                    Group: <strong>[Your Group]</strong>
                </div>
            </header>

            <main>

                <!-- === SUMMARY STATS BAR === -->
                <div class="stats-bar">
                    <div class="stat-card">
                        <div class="num"><xsl:value-of select="count(//line)"/></div>
                        <div class="lbl">Train Lines</div>
                    </div>
                    <div class="stat-card">
                        <div class="num"><xsl:value-of select="count(//trip)"/></div>
                        <div class="lbl">Total Trips</div>
                    </div>
                    <div class="stat-card">
                        <div class="num"><xsl:value-of select="count(//station)"/></div>
                        <div class="lbl">Stations</div>
                    </div>
                    <div class="stat-card">
                        <div class="num"><xsl:value-of select="count(//trip[@type='Rapid'])"/></div>
                        <div class="lbl">Rapid Trains</div>
                    </div>
                    <div class="stat-card">
                        <div class="num"><xsl:value-of select="count(//trip[@type='Coradia'])"/></div>
                        <div class="lbl">Coradia Trains</div>
                    </div>
                </div>

                <!-- === ITERATE OVER EACH LINE === -->
                <xsl:apply-templates select="transport/lines/line"/>

            </main>

            <footer>
                Generated by XSLT transformation &#8211; DSS Project &#169; 2026
            </footer>

        </body>
        </html>
    </xsl:template>


    <!-- ============================================================
         LINE TEMPLATE – renders one section per <line>
         ============================================================ -->
    <xsl:template match="line">

        <!-- Look up departure and arrival station names from the stations list -->
        <xsl:variable name="depId"   select="@departure"/>
        <xsl:variable name="arrId"   select="@arrival"/>
        <xsl:variable name="depName" select="//station[@id=$depId]/@name"/>
        <xsl:variable name="arrName" select="//station[@id=$arrId]/@name"/>

        <section class="line-section">

            <!-- Line header: code + route -->
            <div class="line-header">
                <span class="line-badge">
                    <xsl:value-of select="@code"/>
                </span>
                <span class="line-route">
                    <xsl:value-of select="$depName"/>
                    <span class="line-arrow"> &#8594; </span>
                    <xsl:value-of select="$arrName"/>
                </span>
                <span style="margin-left:auto; opacity:0.75; font-size:0.88em;">
                    <xsl:value-of select="count(trips/trip)"/> trip(s)
                </span>
            </div>

            <!-- Trip table -->
            <table>
                <thead>
                    <tr>
                        <th>Trip Code</th>
                        <th>Departure</th>
                        <th>Arrival</th>
                        <th>Schedule</th>
                        <th>Train Type</th>
                        <th>Class / Price (DA)</th>
                        <th>Days</th>
                    </tr>
                </thead>
                <tbody>
                    <!-- One row per trip -->
                    <xsl:apply-templates select="trips/trip">
                        <!-- Pass station names as parameters via variables are not
                             directly passable; we re-access them in the trip template
                             by climbing up to the parent line element. -->
                    </xsl:apply-templates>
                </tbody>
            </table>

        </section>
    </xsl:template>


    <!-- ============================================================
         TRIP TEMPLATE – renders one <tr> per <trip>
         ============================================================ -->
    <xsl:template match="trip">

        <!-- Re-resolve departure/arrival from the parent <line> -->
        <xsl:variable name="depId"   select="../../@departure"/>
        <xsl:variable name="arrId"   select="../../@arrival"/>
        <xsl:variable name="depName" select="//station[@id=$depId]/@name"/>
        <xsl:variable name="arrName" select="//station[@id=$arrId]/@name"/>

        <tr>
            <!-- Trip code -->
            <td><strong><xsl:value-of select="@code"/></strong></td>

            <!-- Departure city -->
            <td><xsl:value-of select="$depName"/></td>

            <!-- Arrival city -->
            <td><xsl:value-of select="$arrName"/></td>

            <!-- Schedule: departure time → arrival time -->
            <td>
                <xsl:value-of select="schedule/@departure"/>
                &#160;&#8594;&#160;
                <xsl:value-of select="schedule/@arrival"/>
            </td>

            <!-- Train type badge with colour coding -->
            <td>
                <span>
                    <xsl:attribute name="class">
                        badge badge-<xsl:value-of select="@type"/>
                    </xsl:attribute>
                    <xsl:value-of select="@type"/>
                </span>
            </td>

            <!-- All classes and their prices -->
            <td>
                <ul class="class-list">
                    <xsl:for-each select="class">
                        <li>
                            <!-- Class tag, with special colour for VIP -->
                            <span>
                                <xsl:attribute name="class">
                                    class-tag<xsl:if test="@type='VIP'"> vip</xsl:if>
                                </xsl:attribute>
                                <xsl:value-of select="@type"/>
                            </span>
                            <span class="price">
                                <xsl:value-of select="@price"/> DA
                            </span>
                        </li>
                    </xsl:for-each>
                </ul>
            </td>

            <!-- Operating days -->
            <td>
                <span class="days"><xsl:value-of select="days"/></span>
            </td>
        </tr>
    </xsl:template>

</xsl:stylesheet>

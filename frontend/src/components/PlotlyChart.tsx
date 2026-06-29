import React, { useEffect, useRef } from 'react';

interface PlotlyChartProps {
  chartType: string;
  xColumn: string;
  yColumn: string;
  title: string;
  data: any[];
}

export const PlotlyChart: React.FC<PlotlyChartProps> = ({
  chartType,
  xColumn,
  yColumn,
  title,
  data,
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const plotInstanceRef = useRef<any>(null);

  useEffect(() => {
    // Dynamically load Plotly only on client side
    const initPlot = async () => {
      if (!containerRef.current || data.length === 0) return;

      try {
        // Import plotly.js-dist-min dynamically
        // @ts-ignore
        const Plotly = (await import('plotly.js-dist-min')).default;

        let traces: any[] = [];

        if (chartType === 'pie') {
          traces = [
            {
              labels: data.map((row) => row[xColumn]),
              values: data.map((row) => row[yColumn]),
              type: 'pie',
              hole: 0.4,
              marker: {
                colors: [
                  '#06b6d4',
                  '#3b82f6',
                  '#6366f1',
                  '#8b5cf6',
                  '#ec4899',
                  '#f43f5e',
                  '#10b981',
                ],
              },
              textinfo: 'percent+label',
              textposition: 'outside',
            },
          ];
        } else {
          traces = [
            {
              x: data.map((row) => row[xColumn]),
              y: data.map((row) => row[yColumn]),
              type: chartType === 'scatter' ? 'scatter' : chartType,
              mode: chartType === 'scatter' ? 'markers' : undefined,
              marker: {
                color: chartType === 'line' ? '#06b6d4' : undefined,
                colorscale: chartType === 'bar' ? 'Viridis' : undefined,
                size: chartType === 'scatter' ? 10 : undefined,
              },
              line:
                chartType === 'line'
                  ? {
                      color: '#06b6d4',
                      width: 3,
                      shape: 'spline',
                    }
                  : undefined,
              fill: chartType === 'line' ? 'tozeroy' : undefined,
              fillcolor: chartType === 'line' ? 'rgba(6, 182, 212, 0.05)' : undefined,
            },
          ];
        }

        const layout = {
          title: {
            text: title,
            font: {
              family: "'Outfit', sans-serif",
              size: 16,
              color: '#ffffff',
              weight: 'bold',
            },
            x: 0.05,
          },
          paper_bgcolor: 'transparent',
          plot_bgcolor: 'transparent',
          margin: { t: 50, r: 30, l: 60, b: 60 },
          font: {
            family: "'Outfit', sans-serif",
            color: '#9ca3af',
          },
          xaxis: {
            gridcolor: 'rgba(255, 255, 255, 0.04)',
            linecolor: 'rgba(255, 255, 255, 0.08)',
            zeroline: false,
            title: {
              text: xColumn,
              font: { size: 12, color: '#9ca3af' },
            },
          },
          yaxis: {
            gridcolor: 'rgba(255, 255, 255, 0.04)',
            linecolor: 'rgba(255, 255, 255, 0.08)',
            zeroline: false,
            title: {
              text: yColumn,
              font: { size: 12, color: '#9ca3af' },
            },
          },
          showlegend: chartType === 'pie',
          legend: {
            font: { color: '#9ca3af' },
          },
          hoverlabel: {
            bgcolor: '#1f2937',
            bordercolor: '#374151',
            font: { color: '#ffffff', family: "'Outfit', sans-serif" },
          },
        };

        const config = {
          responsive: true,
          displayModeBar: false,
        };

        // Purge existing chart first to avoid rendering duplicates
        Plotly.purge(containerRef.current);
        Plotly.newPlot(containerRef.current, traces, layout, config);
        plotInstanceRef.current = Plotly;
      } catch (err) {
        console.error('Error rendering Plotly chart:', err);
      }
    };

    initPlot();

    return () => {
      if (containerRef.current && plotInstanceRef.current) {
        try {
          plotInstanceRef.current.purge(containerRef.current);
        } catch (e) {
          // ignore purge errors on unmount
        }
      }
    };
  }, [chartType, xColumn, yColumn, title, data]);

  return <div ref={containerRef} style={{ width: '100%', height: '100%', minHeight: '350px' }} />;
};

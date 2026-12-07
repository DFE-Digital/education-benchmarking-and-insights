export interface SchoolCensusChartTooltipProps {
  datum: SchoolCensusChartTooltipPropsData | null;
  x: number;
  y: number;
  focusSource?: FocusSource;
}

export interface SchoolCensusChartTooltipPropsData {
  urn?: string;
  schoolName?: string;
  schoolType?: string;
  laName?: string;
  totalPupils?: number;
  progressBanding?: string;
  progressBandingColour?: string;
  shouldShowKs4ProgressTag?: boolean;
  topRankedAttainment8?: boolean;
  shouldShowAttainment8Tag?: boolean;
}

export interface SchoolCensusChartTooltipsProps {
  data: SchoolCensusChartTooltipPropsData[];
}

export type FocusSource = "keyboard" | "mouse";

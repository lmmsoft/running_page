import type { Locale } from './i18n';
import type { Activity } from './types';

const aliases: Record<string, string> = {
  TrailRun: 'Run',
  VirtualRun: 'Run',
  MountainBikeRide: 'Ride',
  EBikeRide: 'Ride',
  EMountainBikeRide: 'Ride',
  GravelRide: 'Ride',
  VirtualRide: 'Ride',
  IndoorRowing: 'Rowing',
  VirtualRow: 'Rowing',
};

const labels: Record<string, [string, string]> = {
  Run: ['跑步', 'Running'],
  Ride: ['骑行', 'Cycling'],
  Rowing: ['划船', 'Rowing'],
  Walk: ['步行', 'Walking'],
  Hike: ['徒步', 'Hiking'],
  Swim: ['游泳', 'Swimming'],
  WeightTraining: ['力量训练', 'Strength training'],
  Workout: ['训练', 'Workout'],
  Training: ['其他训练', 'Other training'],
};

export function activitySport(activity: Activity): string {
  return aliases[activity.type] ?? activity.type;
}

export function sportLabel(sport: string, locale: Locale): string {
  return labels[sport]?.[locale === 'zh' ? 0 : 1] ?? sport;
}

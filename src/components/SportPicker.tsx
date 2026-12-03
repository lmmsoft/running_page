import { useMemo } from 'react';
import { activitySport, sportLabel } from '../core/sports';
import { useLocale } from '../hooks/useLocale';
import type { Activity, SportFilter } from '../types';

interface SportPickerProps {
  activities: Activity[];
  value: SportFilter;
  onChange: (value: SportFilter) => void;
}

export function SportPicker({ activities, value, onChange }: SportPickerProps) {
  const { locale } = useLocale();
  const sports = useMemo(
    () =>
      [...new Set(activities.map(activitySport).filter(Boolean))].sort((a, b) =>
        sportLabel(a, locale).localeCompare(sportLabel(b, locale), locale)
      ),
    [activities, locale]
  );
  const label = locale === 'zh' ? '运动类型' : 'Sport';

  return (
    <label className="flex items-center gap-2 text-sm">
      <span>{label}</span>
      <select
        value={value}
        onChange={(event) => onChange(event.currentTarget.value)}
        className="rounded-md border border-[var(--color-border)] bg-[var(--color-card)] px-2 py-1"
      >
        <option value="all">
          {locale === 'zh' ? '全部运动' : 'All sports'}
        </option>
        {sports.map((sport) => (
          <option key={sport} value={sport}>
            {sportLabel(sport, locale)}
          </option>
        ))}
      </select>
    </label>
  );
}

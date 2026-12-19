import {MAX_ROWS} from "@/lib/dataset-staging";

export function computeMaxCount(
  chunkCounts: number[],
  questionsPerChunk: number,
  maxDatasetRows = MAX_ROWS,
): number {
  const total =
    chunkCounts.reduce((sum, count) => sum + count, 0) * questionsPerChunk;
  return Math.min(total, maxDatasetRows);
}

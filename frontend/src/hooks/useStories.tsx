import { useQuery } from '@tanstack/react-query'

import { getStories, type GetStoriesParams, type StoryFeedType } from '../api/stories'

export const storyQueryKeys = {
  all: ['stories'] as const,
  lists: () => [...storyQueryKeys.all, 'list'] as const,
  list: (type: StoryFeedType, limit?: number) =>
    [...storyQueryKeys.lists(), { type, limit }] as const,
  details: () => [...storyQueryKeys.all, 'detail'] as const,
  detail: (storyId: number) => [...storyQueryKeys.details(), storyId] as const,
}

export function useStories(params: GetStoriesParams = {}) {
  const storyType = params.type ?? 'new'

  return useQuery({
    queryKey: storyQueryKeys.list(storyType, params.limit),
    queryFn: () =>
      getStories({
        type: storyType,
        limit: params.limit,
      }),
  })
}

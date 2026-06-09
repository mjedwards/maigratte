import { useQuery } from '@tanstack/react-query'

import { getStory } from '../api/stories'
import { storyQueryKeys } from './useStories'

export function useStory(storyId: number | null) {
  return useQuery({
    queryKey: storyId ? storyQueryKeys.detail(storyId) : storyQueryKeys.details(),
    queryFn: () => {
      if (storyId === null) {
        throw new Error('Story ID is required to fetch story details.')
      }
      return getStory(storyId)
    },
    enabled: storyId !== null,
  })
}

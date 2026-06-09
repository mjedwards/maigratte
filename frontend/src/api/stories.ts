import { apiRequest } from './client'

export type StoryFeedType = 'top' | 'best' | 'new'

export interface Story {
  id: number
  title: string
  by: string
  score: number
  descendants: number
  time: number
  url: string | null
  text: string | null
  tags: string[]
  intentTags: string[]
}

export interface StoryDetail extends Story {
  summary: string | null
}

export interface GetStoriesParams {
  type?: StoryFeedType
  limit?: number
}

export async function getStories(
  params: GetStoriesParams = {},
): Promise<Story[]> {
  return apiRequest<Story[]>('/stories', {
    query: {
      type: params.type ?? 'new',
      limit: params.limit,
    },
  })
}

export async function getStory(storyId: number): Promise<StoryDetail> {
  return apiRequest<StoryDetail>(`/stories/${storyId}`)
}

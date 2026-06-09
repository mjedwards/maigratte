import { useEffect, useMemo, useState } from 'react'

import type { StoryFeedType } from '../api/stories'
import { StoryCard } from '../components/StoryCard'
import { StoryModal } from '../components/StoryModal'
import { TagFilter } from '../components/TagFilter'
import { useStories } from '../hooks/useStories'

const STORY_FEEDS: Array<{ key: StoryFeedType; label: string; description: string }> = [
  {
    key: 'new',
    label: 'New',
    description: 'Catch fresh submissions and decide quickly what deserves attention.',
  },
  {
    key: 'top',
    label: 'Top',
    description: 'Browse the most upvoted stories with AI-generated classification.',
  },
  {
    key: 'best',
    label: 'Best',
    description: 'Surface strong signal stories with durable interest and discussion.',
  },
]

export function HomePage() {
  const [feedType, setFeedType] = useState<StoryFeedType>('new')
  const [selectedTechnicalTags, setSelectedTechnicalTags] = useState<string[]>([])
  const [selectedIntentTags, setSelectedIntentTags] = useState<string[]>([])
  const [selectedStoryId, setSelectedStoryId] = useState<number | null>(
    getStoryIdFromUrl(),
  )
  const { data: stories = [], isLoading, isError, error } = useStories({
    type: feedType,
    limit: 20,
  })

  const activeFeed = STORY_FEEDS.find((feed) => feed.key === feedType) ?? STORY_FEEDS[0]
  const availableTechnicalTags = useMemo(
    () => [...new Set(stories.flatMap((story) => story.tags))].sort(),
    [stories],
  )
  const availableIntentTags = useMemo(
    () => [...new Set(stories.flatMap((story) => story.intentTags))].sort(),
    [stories],
  )
  const filteredStories = useMemo(
    () =>
      stories.filter((story) => {
        const matchesTechnical =
          selectedTechnicalTags.length === 0 ||
          selectedTechnicalTags.every((tag) => story.tags.includes(tag))
        const matchesIntent =
          selectedIntentTags.length === 0 ||
          selectedIntentTags.every((tag) => story.intentTags.includes(tag))

        return matchesTechnical && matchesIntent
      }),
    [selectedIntentTags, selectedTechnicalTags, stories],
  )
  const hasActiveFilters =
    selectedTechnicalTags.length > 0 || selectedIntentTags.length > 0

  function handleFeedChange(nextFeed: StoryFeedType) {
    setFeedType(nextFeed)
    setSelectedTechnicalTags([])
    setSelectedIntentTags([])
    closeStoryModal()
  }

  function toggleTechnicalTag(tag: string) {
    setSelectedTechnicalTags((current) =>
      current.includes(tag)
        ? current.filter((selectedTag) => selectedTag !== tag)
        : [...current, tag],
    )
  }

  function toggleIntentTag(tag: string) {
    setSelectedIntentTags((current) =>
      current.includes(tag)
        ? current.filter((selectedTag) => selectedTag !== tag)
        : [...current, tag],
    )
  }

  function openStoryModal(storyId: number) {
    setSelectedStoryId(storyId)
    updateUrlStoryId(storyId)
  }

  function closeStoryModal() {
    setSelectedStoryId(null)
    updateUrlStoryId(null)
  }

  useEffect(() => {
    function handlePopState() {
      setSelectedStoryId(getStoryIdFromUrl())
    }

    window.addEventListener('popstate', handlePopState)
    return () => window.removeEventListener('popstate', handlePopState)
  }, [])

  return (
    <main className="app-shell">
      <section className="hero-panel">
        <p className="eyebrow">Hacker News AI Discovery Platform</p>
        <h1>Scan the feed without reading every thread.</h1>
        <p className="hero-copy">{activeFeed.description}</p>

        <div className="feed-switcher" role="tablist" aria-label="Story feeds">
          {STORY_FEEDS.map((feed) => {
            const isActive = feed.key === feedType

            return (
              <button
                key={feed.key}
                type="button"
                role="tab"
                aria-selected={isActive}
                className={isActive ? 'feed-pill feed-pill--active' : 'feed-pill'}
                onClick={() => handleFeedChange(feed.key)}
              >
                {feed.label}
              </button>
            )
          })}
        </div>
      </section>

      <section className="feed-panel" aria-live="polite">
        <div className="feed-panel__header">
          <div>
            <p className="section-label">Story feed</p>
            <h2>{activeFeed.label} stories</h2>
          </div>
          <span className="story-count">{filteredStories.length} visible</span>
        </div>

        {isLoading ? (
          <div className="status-panel">
            <p>Loading stories...</p>
          </div>
        ) : null}

        {isError ? (
          <div className="status-panel status-panel--error">
            <p>{error instanceof Error ? error.message : 'Failed to load stories.'}</p>
          </div>
        ) : null}

        {!isLoading && !isError ? (
          <>
            {stories.length > 0 ? (
              <>
                <div className="filters-layout">
                  <TagFilter
                    title="Technical tags"
                    tags={availableTechnicalTags}
                    selectedTags={selectedTechnicalTags}
                    onToggle={toggleTechnicalTag}
                    onClear={() => setSelectedTechnicalTags([])}
                    variant="technical"
                  />
                  <TagFilter
                    title="Intent tags"
                    tags={availableIntentTags}
                    selectedTags={selectedIntentTags}
                    onToggle={toggleIntentTag}
                    onClear={() => setSelectedIntentTags([])}
                    variant="intent"
                  />
                </div>

                {filteredStories.length > 0 ? (
                  <div className="story-grid">
                    {filteredStories.map((story) => (
                      <StoryCard
                        key={story.id}
                        story={story}
                        onSelect={openStoryModal}
                      />
                    ))}
                  </div>
                ) : (
                  <div className="status-panel">
                    <p>
                      {hasActiveFilters
                        ? 'No stories match the current filter combination.'
                        : 'No stories are available in this feed right now.'}
                    </p>
                    {hasActiveFilters ? (
                      <button
                        type="button"
                        className="status-action"
                        onClick={() => {
                          setSelectedTechnicalTags([])
                          setSelectedIntentTags([])
                        }}
                      >
                        Clear all filters
                      </button>
                    ) : null}
                  </div>
                )}
              </>
            ) : (
              <div className="story-grid">
                <div className="status-panel">
                  <p>No stories are available in this feed right now.</p>
                </div>
              </div>
            )}
          </>
        ) : null}
      </section>

      <StoryModal
        storyId={selectedStoryId}
        onClose={closeStoryModal}
      />
    </main>
  )
}

function getStoryIdFromUrl(): number | null {
  const params = new URLSearchParams(window.location.search)
  const rawStoryId = params.get('storyId')
  if (rawStoryId === null) {
    return null
  }

  const storyId = Number(rawStoryId)
  if (!Number.isInteger(storyId) || storyId <= 0) {
    return null
  }

  return storyId
}

function updateUrlStoryId(storyId: number | null) {
  const url = new URL(window.location.href)
  if (storyId === null) {
    url.searchParams.delete('storyId')
  } else {
    url.searchParams.set('storyId', String(storyId))
  }

  const nextUrl = `${url.pathname}${url.search}${url.hash}`
  window.history.pushState({}, '', nextUrl)
}

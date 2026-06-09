import type { Story } from '../api/stories'
import { TagBadge } from './TagBadge'

interface StoryCardProps {
  story: Story
  onSelect: (storyId: number) => void
}

export function StoryCard({ story, onSelect }: StoryCardProps) {
  return (
    <article
      className="story-card"
      role="button"
      tabIndex={0}
      onClick={() => onSelect(story.id)}
      onKeyDown={(event) => {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault()
          onSelect(story.id)
        }
      }}
    >
      <div className="story-card__topline">
        <span>{story.by}</span>
        <span>{story.score} points</span>
        <span>{story.descendants} comments</span>
      </div>

      <h2 className="story-card__title">
        {story.url ? (
          <a
            href={story.url}
            target="_blank"
            rel="noreferrer"
            onClick={(event) => event.stopPropagation()}
          >
            <span className="story-card__title-text">{story.title}</span>
          </a>
        ) : (
          <span className="story-card__title-text">{story.title}</span>
        )}
      </h2>

      {story.text ? <p className="story-card__text">{story.text}</p> : null}

      <div className="story-card__tags">
        {story.tags.map((tag) => (
          <TagBadge key={`tech-${story.id}-${tag}`} label={tag} variant="technical" />
        ))}
        {story.intentTags.map((tag) => (
          <TagBadge key={`intent-${story.id}-${tag}`} label={tag} variant="intent" />
        ))}
      </div>

      <div className="story-card__actions">
        <button
          type="button"
          className="story-card__learn-more"
          onClick={(event) => {
            event.stopPropagation()
            onSelect(story.id)
          }}
        >
          Learn more
        </button>
      </div>
    </article>
  )
}

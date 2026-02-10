
import React from 'react';
import FolderIcon from './FolderIcon';

export default function EmptyState() {
    // From DSL: Folder at relativeX:159, relativeY:144 within container
    // "Try a review" at relativeX:161, relativeY:508 (absolute from container top including title area ~57px)
    // So relative to content area (after 57px title): folder ~87px, text ~451px

    return (
        <div className="relative w-full h-full">
            {/* Folder Icon - 81×66px */}
            <div className="absolute w-[81px] h-[66px]" style={{ left: '145px', top: '87px' }}>
                <FolderIcon />
            </div>

            {/* "Try a review" text */}
            <div className="absolute" style={{ left: '147px', top: '221px' }}>
                <p className="text-body-lg font-normal text-text-placeholder font-bricolage">Try a review</p>
            </div>
        </div>
    );
}

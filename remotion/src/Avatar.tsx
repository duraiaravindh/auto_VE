import React from 'react';

// Cartoon "student" avatar that stands in for the man in the AI Class Reels (user, 2026-12-02: "mask the man face
// with a avatar"). Used two ways: as a mask that follows his face in the footage, and in his STUDENT chat bubble.
// Flat style: lilac disc, warm-brown face, black hair, round glasses, a small smile and a graduation cap.
export const StudentAvatar: React.FC<{size: number; ring?: string; style?: React.CSSProperties}> = ({size, ring = '#B79CFF', style}) => (
	<svg width={size} height={size} viewBox="0 0 200 200" style={style}>
		<circle cx={100} cy={100} r={96} fill={ring} stroke="#4A2C5E" strokeWidth={6} />
		<circle cx={100} cy={100} r={84} fill="#EEE6FF" />
		{/* ears and face */}
		<circle cx={44} cy={116} r={13} fill="#A8714E" stroke="#4A2C5E" strokeWidth={4} />
		<circle cx={156} cy={116} r={13} fill="#A8714E" stroke="#4A2C5E" strokeWidth={4} />
		<ellipse cx={100} cy={118} rx={56} ry={60} fill="#B97C56" stroke="#4A2C5E" strokeWidth={5} />
		{/* hair */}
		<path d="M46 108 C44 70 70 56 100 56 C132 56 158 70 154 108 C146 88 128 80 100 82 C74 82 56 90 46 108 Z" fill="#1E1A22" />
		{/* glasses */}
		<circle cx={78} cy={118} r={17} fill="#ffffff55" stroke="#1E1A22" strokeWidth={6} />
		<circle cx={122} cy={118} r={17} fill="#ffffff55" stroke="#1E1A22" strokeWidth={6} />
		<path d="M95 117 H105" stroke="#1E1A22" strokeWidth={5} />
		<circle cx={78} cy={119} r={4} fill="#1E1A22" />
		<circle cx={122} cy={119} r={4} fill="#1E1A22" />
		{/* smile */}
		<path d="M84 150 Q100 162 116 150" stroke="#4A2C5E" strokeWidth={5} fill="none" strokeLinecap="round" />
		{/* graduation cap */}
		<path d="M100 22 L164 44 L100 66 L36 44 Z" fill="#2E2450" stroke="#4A2C5E" strokeWidth={3} strokeLinejoin="round" />
		<path d="M70 54 V70 C86 80 114 80 130 70 V54 L100 66 Z" fill="#2E2450" />
		<path d="M150 49 V82" stroke="#FFD65C" strokeWidth={5} strokeLinecap="round" />
		<circle cx={150} cy={86} r={6} fill="#FFD65C" />
	</svg>
);

import * as React from "react";

// Codes such as "3100-4413", "KR-2231" or "SEC-55/1448" inside Arabic text: without isolation the digits after
// Arabic letters become Arabic numbers and the parts are shown in reverse order ("4413-3100").
const CODE = /([A-Za-z0-9]+(?:[-/._][A-Za-z0-9]+)+)/g;

/** Free text (titles, names) with every code-like token kept left to right; the text itself keeps its direction. */
export function BidiText({ text }: { text: string | null | undefined }) {
	if (!text) return null;
	const parts = text.split(CODE);
	if (parts.length === 1) return <>{text}</>;
	return (
		<>
			{parts.map((part, i) =>
				i % 2 === 1 ? (
					<bdi key={i} dir="ltr">
						{part}
					</bdi>
				) : (
					<React.Fragment key={i}>{part}</React.Fragment>
				),
			)}
		</>
	);
}

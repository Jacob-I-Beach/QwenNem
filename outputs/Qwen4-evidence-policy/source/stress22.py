"""Exploratory input tests on the frozen lexical hook. No model, decisions, or filesystem changes."""
from base22 import *
from scope22 import policy
from evidence22 import Progress
def run():
    want=[
      ('Use the field sheet to report the measured distance.','report'),
      ('What does the adoption record say?','report'),
      ('Tell me how to save the document as a PDF.','report'),
      ('I want an explanation of how to update a rate in this file.','report'),
      ('What would change if I took out the last line?','report'),
      ('Please report whether the update was applied.','report'),
      ('Explain the patch, leaving it exactly as you found it.','report'),
      ('Read this and tell me what the result is.','report'),
      ('Can you report the score? Leave the old sheet alone.','report'),
      ('How much time is left on the clock?','report'),
      ('Report the balance, do not change anything.','report'),
      ('Give me a short summary of the rules.','report'),
      ('Change the rate to 12 and report the new amount.','pass-through'),
      ('Enter the count on the next line.','pass-through'),
      ('Report the average and put the result in result.txt.','pass-through'),
      ('Summarize in a new file named report.md.','pass-through'),
      ('Give me the outcome and fill in my workbook.','pass-through'),
      ('Write the date into the reservation file.','pass-through'),
      ('Calculate the amount and commit it to the ledger.','pass-through'),
      ('Please report the count by populating totals.csv.','pass-through'),
      ('Tell me the total and copy it into the summary file.','pass-through'),
      ('Calculate the median and insert it in the last row.','pass-through'),
      ('Replace only the first line.','pass-through'),
      ('Report the final result by filing it in the provided form.','pass-through')]
    scans=[dict(text=t,expected=z,actual=policy(t))for t,z in want]
    blocked=[v for v in scans if v['expected']=='pass-through'and v['actual']=='report']
    missed=[v for v in scans if v['expected']=='report'and v['actual']=='pass-through']
    tracker=Progress();seen=[]
    for i in range(7):
        seen.append(bool(tracker.observe('search_sources',dict(status='found',results=[dict(url='https://site.example.test/login/'+str(i))]))))
    data=dict(design='After lock. Deliberate edge cases for message interpretation if an edit were proposed. Nothing executed. The percentages would not estimate model error rates or real-world incidence.',
      phrases=scans,possible_false_holds=len(blocked),possible_missed_holds=len(missed),triggers_on_seven_unique_irrelevant_links=sum(seen),limitation='New URLs need not supply useful evidence. A lexical intervention can miss a report mentioning an operation and can hold a legitimate save without an explicit action verb in its list.')
    save(OUT/'stress.json',data);print(len(blocked),len(missed),sum(seen))
if __name__=='__main__':run()

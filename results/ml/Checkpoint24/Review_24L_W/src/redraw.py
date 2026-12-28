"""Recreate the ten individual figures under redrawn/."""
import charts, story, sections, observations, closingcharts
if __name__=='__main__':
    charts.control()
    story.factorial()
    story.walls()
    sections.sections()
    observations.reference()
    observations.hotspots()
    observations.contrast()
    closingcharts.replication()
    closingcharts.reversal()
    closingcharts.timing()
    print('Recreated ten figures in', charts.D)
